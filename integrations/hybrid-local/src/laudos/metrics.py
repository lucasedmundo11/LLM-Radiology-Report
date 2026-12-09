"""Metrics on controlled edits; failures and abstentions remain in denominators."""

import random
import statistics


def auc(labels, risks):
    positive = [risk for label, risk in zip(labels, risks) if label == 1]
    negative = [risk for label, risk in zip(labels, risks) if label == 0]
    if not positive or not negative:
        return None
    return sum((p > n) + 0.5 * (p == n) for p in positive for n in negative) / (
        len(positive) * len(negative)
    )


def macro_f1(labels, predictions):
    values = []
    for target in (0, 1):
        tp = sum(y == target and p == target for y, p in zip(labels, predictions))
        fp = sum(y != target and p == target for y, p in zip(labels, predictions))
        fn = sum(y == target and p != target for y, p in zip(labels, predictions))
        denominator = 2 * tp + fp + fn
        values.append(2 * tp / denominator if denominator else 0.0)
    return statistics.mean(values)


def quantiles(values):
    if not values:
        return None
    ordered = sorted(values)

    def percentile(p):
        position = (len(ordered) - 1) * p
        lower = int(position)
        upper = min(lower + 1, len(ordered) - 1)
        return ordered[lower] + (ordered[upper] - ordered[lower]) * (position - lower)

    return {"mean": statistics.mean(values), "q1": percentile(.25),
            "median": percentile(.5), "q3": percentile(.75)}


def paired_values(rows):
    groups = {}
    for row in rows:
        groups.setdefault(row["group_id"], {})[row["variant"]] = row
    differences = []
    expected = 0
    for variants in groups.values():
        original = variants.get("original")
        if original is None:
            continue
        for name, changed in variants.items():
            if name == "original":
                continue
            expected += 1
            if original.get("quality") is not None and changed.get("quality") is not None:
                differences.append(original["quality"] - changed["quality"])
    return differences, expected


def summarize(rows, threshold=1.5, bootstrap=1000, seed=42):
    total = len(rows)
    valid = [row for row in rows if row["status"] == "ok"]
    scored = [row for row in valid if row["quality"] is not None]
    labeled = [row for row in scored if row.get("label") is not None]
    labels = [row["label"] for row in labeled]
    risks = [2 - row["quality"] for row in labeled]
    predictions = [int(row["quality"] < threshold) for row in labeled]
    difference, expected = paired_values(rows)
    class_counts = {str(label): labels.count(label) for label in (0, 1)}
    groups = {}
    for row in labeled:
        groups.setdefault(row["group_id"], []).append(row)
    intervals = []
    if len(groups) >= 2 and len(set(labels)) == 2:
        rng = random.Random(seed)
        keys = sorted(groups)
        for _ in range(bootstrap):
            sample = [row for key in rng.choices(keys, k=len(keys)) for row in groups[key]]
            value = auc([row["label"] for row in sample], [2 - row["quality"] for row in sample])
            if value is not None:
                intervals.append(value)
    intervals.sort()
    ci = ([intervals[int(.025 * (len(intervals) - 1))],
           intervals[int(.975 * (len(intervals) - 1))]] if intervals else None)
    by_variant = {}
    for name in sorted({row["variant"] for row in rows}):
        subset = [row for row in rows if row["variant"] == name]
        available = [row for row in subset if row.get("quality") is not None]
        by_variant[name] = {
            "n": len(subset), "n_scored": len(available),
            "flagged_fraction_scored": (
                sum(row["quality"] < threshold for row in available) / len(available)
                if available else None
            ),
        }
    return {
        "n_total": total, "n_valid_json": len(valid), "n_scored": len(scored),
        "n_labeled_scored": len(labeled), "class_counts_scored": class_counts,
        "valid_json_rate": len(valid) / total if total else None,
        "score_coverage": len(scored) / total if total else None,
        "macro_f1": macro_f1(labels, predictions) if len(set(labels)) == 2 else None,
        "auroc": auc(labels, risks),
        "auroc_cluster_bootstrap_95_ci": ci,
        "bootstrap_valid_replicates": len(intervals),
        "quality_summary": quantiles([row["quality"] for row in scored]),
        "latency_seconds_summary": quantiles([
            row["latency_seconds"] for row in rows if row.get("latency_seconds") is not None
        ]),
        "paired_n_expected": expected, "paired_n_scored": len(difference),
        "paired_ranking_accuracy": (
            sum(value > 0 for value in difference) / len(difference) if difference else None
        ),
        "paired_quality_delta_summary": quantiles(difference),
        "by_variant": by_variant,
        "threshold": threshold,
        "interpretation": "Controlled-edit labels are not expert labels of clinical quality.",
    }
