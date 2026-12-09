"""Resumable, local extraction of a limited vocabulary from report sections."""

import argparse
import csv
import fcntl
import hashlib
import hmac
import json
import os
import re
import secrets
import sqlite3
import time
from pathlib import Path

from laudos.evaluate import sections

VOCABULARY = {
    "effusion": r"effusions?",
    "pneumothorax": r"pneumothora(?:x|ces)",
    "atelectasis": r"atelectasis|atelectatic",
    "pulmonary_opacity": r"opacit(?:y|ies)|opacification",
    "consolidation": r"consolidations?",
    "pulmonary_edema": r"pulmonary edema|pulmonary oedema",
    "cardiomegaly": r"cardiomegaly|enlarged cardiac silhouette",
    "pneumonia": r"pneumonia",
    "pulmonary_nodule": r"(?:pulmonary|lung) nodules?",
    "emphysema": r"emphysema|emphysematous",
    "fracture": r"fractures?",
    "hemorrhage": r"hemorrhage|haemorrhage|hemorrhagic",
    "infarct": r"infarcts?|infarction",
    "mass": r"mass(?:es)?",
    "lymphadenopathy": r"lymphadenopathy|adenopathy",
    "ascites": r"ascites",
    "hydronephrosis": r"hydronephrosis",
    "obstruction": r"obstruction",
}
PATTERNS = {name: re.compile(r"\b(?:" + pattern + r")\b", re.I)
            for name, pattern in VOCABULARY.items()}
STATES = ("affirmed", "negated", "uncertain", "historical", "ambiguous")
NEGATIVE = re.compile(
    r"\b(?:no(?: evidence of)?|without|negative for|absence of|free of|"
    r"neither|not (?:seen|identified|demonstrated))\b", re.I
)
UNCERTAIN = re.compile(
    r"\b(?:possible|possibly|probable|probably|suspected|suspicious|may|might|"
    r"could|cannot exclude|can't exclude|not excluded|questionable|"
    r"concern for|suggest(?:s|ing|ive of)?|compatible with|versus|vs\.?)\b", re.I
)
HISTORY = re.compile(r"\b(?:history of|previously|prior|old|chronic|resolved|resolution of)\b", re.I)


def polarity(clause, start, end):
    """Conservative finite-window heuristics, not a clinical NLP gold standard."""
    prefix = clause[:start]
    # Contrast ends the scope; comma alone does not end coordinated negation.
    prefix = re.split(r"\b(?:but|however|although|except)\b|;", prefix, flags=re.I)[-1]
    prefix = " ".join(prefix.split()[-12:])
    suffix = " ".join(clause[end:].split()[:8])
    # "No change in effusion" is not evidence of absence of effusion.
    prefix = re.sub(r"\bno (?:significant )?(?:interval )?change(?:s)?(?: in)?\b", "", prefix, flags=re.I)
    if HISTORY.search(prefix) or re.match(r"\s*(?:has |is )?resolved\b", suffix, re.I):
        return "historical"
    if UNCERTAIN.search(prefix) or re.search(r"\b(?:not excluded|cannot be excluded)\b", suffix, re.I):
        return "uncertain"
    if NEGATIVE.search(prefix) or re.match(
        r"\s*(?:(?:is|are|was|were) )?(?:not (?:seen|identified|present)|absent|excluded)\b",
        suffix, re.I,
    ):
        return "negated"
    if re.search(r"\b(?:rule out|evaluate for|evaluation for|if|unless|whether|not)\b", prefix, re.I):
        return "ambiguous"
    return "affirmed"


def extract(text):
    found = sections(text)
    relevant = [(name, found[name]) for name in ("FINDINGS", "IMPRESSION") if found.get(name)]
    if not text.strip():
        return "empty_text", []
    if not relevant:
        return "unassessed_sections", []
    mentions = []
    for section, content in relevant:
        for clause in re.split(r"(?<=[.!?])\s+|\n|;", content):
            for term, pattern in PATTERNS.items():
                for match in pattern.finditer(clause):
                    mentions.append({
                        "term": term, "state": polarity(clause, match.start(), match.end()),
                        "section": section, "evidence": clause.strip(),
                    })
    return ("ok" if mentions else "no_vocabulary_match"), mentions


def source_hash(path):
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(8 * 1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def token(key, category, value):
    return hmac.new(key, f"{category}:{value}".encode(), hashlib.sha256).hexdigest()


def connect(path):
    db = sqlite3.connect(path, timeout=30)
    db.execute("PRAGMA journal_mode=WAL")
    db.execute("PRAGMA synchronous=FULL")
    db.executescript("""
        CREATE TABLE IF NOT EXISTS metadata(key TEXT PRIMARY KEY, value TEXT NOT NULL);
        CREATE TABLE IF NOT EXISTS notes(
            note_token TEXT PRIMARY KEY, patient_token TEXT NOT NULL,
            input_row INTEGER UNIQUE NOT NULL, status TEXT NOT NULL,
            mentions_json TEXT NOT NULL
        );
        CREATE TABLE IF NOT EXISTS findings(
            note_token TEXT NOT NULL, patient_token TEXT NOT NULL,
            term TEXT NOT NULL, state TEXT NOT NULL,
            PRIMARY KEY(note_token, term, state),
            FOREIGN KEY(note_token) REFERENCES notes(note_token)
        );
        CREATE INDEX IF NOT EXISTS notes_patient ON notes(patient_token);
        CREATE INDEX IF NOT EXISTS findings_term_state_patient ON findings(term,state,patient_token);
    """)
    return db


def getmeta(db):
    return {key: json.loads(value) for key, value in db.execute("SELECT key,value FROM metadata")}


def setmeta(db, **values):
    db.executemany("INSERT OR REPLACE INTO metadata VALUES (?,?)",
                   [(key, json.dumps(value)) for key, value in values.items()])


def safe_cell(value):
    if isinstance(value, str) and value.lstrip().startswith(("=", "+", "-", "@")):
        return "'" + value
    return value


def atomic_csv(path, header, rows):
    temp = path.with_suffix(".csv.tmp")
    with temp.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.writer(stream)
        writer.writerow(header)
        for row in rows:
            writer.writerow([safe_cell(value) for value in row])
        stream.flush()
        os.fsync(stream.fileno())
    os.replace(temp, path)
    os.chmod(path, 0o600)


def export(db, output):
    meta = getmeta(db)
    total_notes, patients = db.execute(
        "SELECT COUNT(*),COUNT(DISTINCT patient_token) FROM notes"
    ).fetchone()
    assessed_patients = db.execute(
        "SELECT COUNT(DISTINCT patient_token) FROM notes WHERE status IN ('ok','no_vocabulary_match')"
    ).fetchone()[0]
    atomic_csv(output / "notes.csv",
               ["note_token", "patient_token", "input_row", "extraction_status", "mentions_json"],
               db.execute("SELECT * FROM notes ORDER BY input_row"))
    atomic_csv(output / "findings.csv",
               ["note_token", "patient_token", "term", "assertion_state"],
               db.execute("SELECT * FROM findings ORDER BY note_token,term,state"))

    def patient_rows():
        findings = iter(db.execute(
            "SELECT patient_token,term,state FROM findings GROUP BY patient_token,term,state "
            "ORDER BY patient_token,term,state"
        ))
        current = next(findings, None)
        for patient, count, eligible in db.execute(
            "SELECT patient_token,COUNT(*),SUM(status IN ('ok','no_vocabulary_match')) "
            "FROM notes GROUP BY patient_token ORDER BY patient_token"
        ):
            terms = {state: [] for state in STATES}
            while current is not None and current[0] == patient:
                terms[current[2]].append(current[1])
                current = next(findings, None)
            conflict = set(terms["affirmed"]) & set(terms["negated"])
            yield [patient, count, eligible, *[json.dumps(terms[state]) for state in STATES],
                   json.dumps(sorted(conflict))]

    atomic_csv(output / "patients.csv",
               ["patient_token", "n_notes", "n_notes_assessed", *[f"{s}_terms" for s in STATES],
                "affirmed_and_negated_terms_across_notes"], patient_rows())
    frequencies = []
    for term in VOCABULARY:
        item = {"term": term, "denominator_all_patients": patients,
                "denominator_assessed_patients": assessed_patients}
        for state in STATES:
            notes_n, patients_n = db.execute(
                "SELECT COUNT(*),COUNT(DISTINCT patient_token) FROM findings WHERE term=? AND state=?",
                (term, state),
            ).fetchone()
            item[f"{state}_notes"] = notes_n
            item[f"{state}_patients"] = patients_n
        item["affirmed_fraction_all_patients"] = (
            item["affirmed_patients"] / patients if patients else None
        )
        frequencies.append(item)
    columns = list(frequencies[0])
    atomic_csv(output / "population_frequencies.csv", columns,
               ([item[key] for key in columns] for item in frequencies))
    summary = {
        "completed": meta["completed"], "processed_rows": meta["processed_rows"],
        "n_notes": total_notes, "n_patients": patients,
        "n_assessed_patients": assessed_patients,
        "extraction_status_counts": dict(db.execute(
            "SELECT status,COUNT(*) FROM notes GROUP BY status"
        )),
        "method": "local finite-vocabulary rules; no LLM inference",
        "source_sha256": meta["source_sha256"], "extractor_sha256": meta["extractor_sha256"],
        "frequencies": frequencies,
        "interpretation": "Documented mentions across this subset, not disease prevalence or average health.",
        "limitations": [
            "Finite vocabulary and heuristic assertion detection are not clinically validated.",
            "No match or no assessed sections does not mean healthy.",
            "Patient counted once per term/state; multiple states can coexist across time.",
            "Findings may be historical, uncertain, non-pulmonary or ambiguous.",
            "The initial 500000-report extraction is not representative of all patients.",
            "Pseudonymized IDs and evidence remain restricted MIMIC derivatives.",
        ],
    }
    temp = output / "summary.json.tmp"
    with temp.open("w", encoding="utf-8") as stream:
        json.dump(summary, stream, indent=2)
        stream.flush()
        os.fsync(stream.fileno())
    os.replace(temp, output / "summary.json")
    os.chmod(output / "summary.json", 0o600)
    return summary


def process(source, output, authorized=False, batch_size=1000, stop_after=0, extractor=extract):
    from laudos.cli import private_destination

    if not authorized:
        raise PermissionError("Individual MIMIC access and DUA must be confirmed.")
    if batch_size < 1 or stop_after < 0:
        raise ValueError("Invalid batch size or stop limit.")
    source, output = Path(source).resolve(), Path(output).resolve()
    private_destination(output)
    if source.suffix.lower() != ".csv":
        raise ValueError("Resume by byte offset requires a complete, uncompressed UTF-8 .csv.")
    output.mkdir(parents=True, exist_ok=True)
    os.chmod(output, 0o700)
    with (output / "writer.lock").open("a") as lock:
        try:
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError as error:
            raise RuntimeError("Another writer is already processing this output directory.") from error
        fingerprint = source_hash(source)
        extractor_hash = source_hash(Path(__file__))
        db = connect(output / "results.sqlite")
        os.chmod(output / "results.sqlite", 0o600)
        try:
            with source.open("rb") as stream:
                # csv consumes whole logical records, including quoted multiline text.
                lines = iter(lambda: stream.readline().decode("utf-8"), "")
                csv.field_size_limit(2**31 - 1)
                header = next(csv.reader(lines, strict=True), None)
                if not header or len(header) != len(set(header)):
                    raise ValueError("Missing or duplicate CSV header.")
                if not {"note_id", "subject_id", "text"}.issubset(header):
                    raise ValueError("Expected note_id, subject_id and text.")
                meta = getmeta(db)
                if not meta:
                    with db:
                        setmeta(db, source_sha256=fingerprint, extractor_sha256=extractor_hash,
                                header=header, offset=stream.tell(), processed_rows=0,
                                completed=False, key_hex=secrets.token_hex(32))
                    meta = getmeta(db)
                if (meta["source_sha256"] != fingerprint or meta["extractor_sha256"] != extractor_hash
                        or meta["header"] != header):
                    raise ValueError("Input or extractor changed: use a new output directory.")
                if meta["completed"]:
                    summary = export(db, output)
                    print(f"Already complete: {summary['n_notes']} notes; no reprocessing.")
                    return summary
                key = bytes.fromhex(meta["key_hex"])
                stream.seek(meta["offset"])
                reader = csv.DictReader(iter(lambda: stream.readline().decode("utf-8"), ""),
                                        fieldnames=header, strict=True)
                processed = meta["processed_rows"]
                start = time.perf_counter()
                pending = 0
                finished = False
                try:
                    db.execute("BEGIN IMMEDIATE")
                    while True:
                        if stop_after and processed >= stop_after:
                            break
                        row = next(reader, None)
                        if row is None:
                            finished = True
                            break
                        if None in row or any(value is None for value in row.values()):
                            raise ValueError(f"Malformed CSV at logical record {processed + 1}; batch rolled back.")
                        if not row["note_id"].strip() or not row["subject_id"].strip():
                            raise ValueError(f"Missing IDs at logical record {processed + 1}; batch rolled back.")
                        status, mentions = extractor(row["text"])
                        note_id = token(key, "note", row["note_id"])
                        patient_id = token(key, "patient", row["subject_id"])
                        processed += 1
                        try:
                            db.execute("INSERT INTO notes VALUES (?,?,?,?,?)", (
                                note_id, patient_id, processed, status, json.dumps(mentions),
                            ))
                        except sqlite3.IntegrityError as error:
                            raise ValueError(f"Duplicate note at logical record {processed}; batch rolled back.") from error
                        db.executemany("INSERT INTO findings VALUES (?,?,?,?)", [
                            (note_id, patient_id, term, state)
                            for term, state in sorted({(m["term"], m["state"]) for m in mentions})
                        ])
                        pending += 1
                        if pending >= batch_size:
                            setmeta(db, offset=stream.tell(), processed_rows=processed, completed=False)
                            db.commit()
                            pending = 0
                            if processed % 25000 == 0:
                                print(f"Checkpoint: {processed} notes persisted.", flush=True)
                            db.execute("BEGIN IMMEDIATE")
                    setmeta(db, offset=stream.tell(), processed_rows=processed, completed=finished)
                    db.commit()
                except BaseException:
                    db.rollback()
                    raise
                summary = export(db, output)
                print(json.dumps({
                    "completed": finished, "notes": summary["n_notes"],
                    "patients": summary["n_patients"], "elapsed_seconds": round(time.perf_counter() - start, 1),
                    "output": output.name,
                }))
                return summary
        finally:
            db.close()


def main(argv=None):
    parser = argparse.ArgumentParser(description="Private, resumable documented-finding extraction. Not diagnosis.")
    parser.add_argument("--input", required=True)
    parser.add_argument("--output", default="outputs/private/radiology-population")
    parser.add_argument("--authorized", action="store_true")
    parser.add_argument("--batch-size", type=int, default=1000)
    parser.add_argument("--stop-after", type=int, default=0,
                        help="Stop at total committed/input records for a pilot; 0 means all.")
    args = parser.parse_args(argv)
    try:
        process(args.input, args.output, args.authorized, args.batch_size, args.stop_after)
    except KeyboardInterrupt:
        print("Interrupted: last complete batch is preserved. Rerun the same command to resume.")
        raise SystemExit(130)


if __name__ == "__main__":
    main()
