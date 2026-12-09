"""Import aggregate-only published tables at a fixed commit; no clinical data or inference."""

import argparse
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import re
import subprocess

REPOSITORY = "lucasedmundo11/LLM-Radiology-Report"
REVISION = "8b73e0cc18195738cb67566924a81a04e6383cd1"
TABLE = "paper/tabelas/p_deteccao.tex"


def parse_detection(text):
    rows = []
    for line in text.splitlines():
        if "&" not in line or "Modelo &" in line:
            continue
        cells = [part.strip().removesuffix(r"\\").strip() for part in line.split("&")]
        if len(cells) != 5:
            raise ValueError("Unexpected source table shape.")
        name = cells[0].replace(r"$^\ast$", "").strip()
        values = []
        for cell in cells[1:]:
            match = re.fullmatch(r"(\d,\d+)(?: \[(\d,\d+)--(\d,\d+)\])?", cell)
            if not match:
                raise ValueError("Unexpected numeric table cell.")
            estimate, low, high = (
                float(value.replace(",", ".")) if value is not None else None
                for value in match.groups()
            )
            if not 0 <= estimate <= 1 or (low is not None and not 0 <= low <= estimate <= high <= 1):
                raise ValueError("Invalid reported proportion or interval.")
            values.append({"estimate": estimate, "ci95": [low, high] if low is not None else None})
        rows.append({
            "model": name, "sensitivity": values[0], "specificity": values[1],
            "auroc": values[2], "sensitivity_at_specificity_90": values[3]["estimate"],
            "exploratory_posthoc": name == "Ensemble-5",
        })
    if len(rows) != 9 or len({row["model"] for row in rows}) != 9:
        raise ValueError("Expected seven models, one rule baseline and one exploratory ensemble.")
    return rows


def fetch(path):
    return subprocess.check_output([
        "gh", "api", f"repos/{REPOSITORY}/contents/{path}?ref={REVISION}",
        "-H", "Accept: application/vnd.github.raw+json",
    ])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()
    if args.output.exists():
        raise FileExistsError("Use a new aggregate evidence directory.")
    sources = {}
    table = None
    for path in (TABLE, "paper/tabelas/p_estab_custo.tex", "paper/tabelas/p_pares.tex",
                 "paper/tabelas/p_troca.tex", "docs/03-metodologia.md", "docs/05-resultados.md",
                 "docs/06-analise-adversarial.md", "paper/secoes/06-declaracao-ia.tex"):
        content = fetch(path)
        sources[path] = {
            "url": f"https://github.com/{REPOSITORY}/blob/{REVISION}/{path}",
            "sha256": hashlib.sha256(content).hexdigest(),
        }
        if path == TABLE:
            table = content.decode()
    result = {
        "repository": REPOSITORY, "revision": REVISION,
        "imported_at": datetime.now(timezone.utc).isoformat(),
        "evidence_status": "Reported by collaborator; source tables inspected; individual outputs not available.",
        "recomputed_from_individual_predictions": False,
        "license_url": f"https://github.com/{REPOSITORY}/blob/{REVISION}/LICENSE",
        "design": {
            "original_reports": 300, "original_patients": 300, "perturbed_copies": 300,
            "evaluation_items_per_model": 600, "modalities": 5, "originals_per_modality": 60,
            "error_types": ["omissao", "insercao", "ortografia", "lateralidade", "outros"],
            "perturbations_per_type": 60, "seed": 42,
            "overlap_with_local_cohort": "unknown; cohorts must not be added",
        },
        "sources": sources, "detection": parse_detection(table),
        "warnings": [
            "Original is not synonymous with clinically correct.",
            "Paired original/perturbed observations require pair-level uncertainty analysis.",
            "Ensemble membership selected after observing performance; exploratory only.",
            "Reported DeLong intervals in this table; paired cluster bootstrap reported separately.",
            "Do not compare AUROC on these 600 items with accuracy on the separate fictional 15-item test.",
            "No new combined pipeline or clinical expert validation was executed by importing these aggregates.",
        ],
    }
    args.output.mkdir(parents=True)
    (args.output / "lucas-reported-results.json").write_text(json.dumps(result, indent=2))
    print(json.dumps({"revision": REVISION, "aggregate_rows": len(result["detection"]),
                      "individual_clinical_data_downloaded": False, "inference_executed": False}))


if __name__ == "__main__":
    main()
