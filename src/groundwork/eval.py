"""A tiny, framework-free evaluation harness.

Read labeled items, run a prediction function over each, and emit accuracy /
precision / recall (overall, per-class, and per arbitrary group) plus the list of
misclassifications — written to a timestamped output directory so runs are
reproducible and comparable. No eval framework, no dependencies.
"""

from __future__ import annotations

import csv
import json
import logging
from collections.abc import Callable, Iterable
from datetime import datetime
from pathlib import Path

logger = logging.getLogger(__name__)


def load_csv_manifest(path: str | Path) -> list[dict]:
    """Read a labeled CSV manifest into a list of row dicts (header = keys)."""
    with open(path, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def _derive_labels(valid: list[dict], label_key: str, prediction_key: str) -> list[str]:
    labels: set[str] = set()
    for r in valid:
        labels.add(r[label_key])
        labels.add(r[prediction_key])
    return sorted(labels)


def _group_accuracy(
    valid: list[dict], field: str, label_key: str, prediction_key: str
) -> dict[str, dict]:
    groups: dict[str, dict] = {}
    for r in valid:
        key = r.get(field, "")
        if not key:
            continue
        stats = groups.setdefault(key, {"total": 0, "correct": 0})
        stats["total"] += 1
        if r[label_key] == r[prediction_key]:
            stats["correct"] += 1
    for stats in groups.values():
        stats["accuracy"] = round(stats["correct"] / stats["total"], 4)
    return groups


def compute_metrics(
    results: list[dict],
    *,
    label_key: str = "label",
    prediction_key: str = "prediction",
    labels: list[str] | None = None,
    group_by: Iterable[str] = (),
) -> dict:
    """Compute accuracy/precision/recall from result rows.

    A row is *valid* when ``prediction_key`` is not ``None`` (others are counted
    as errors). ``labels`` defaults to every label/prediction seen. ``group_by``
    names extra row fields to also break accuracy down by (e.g. ``"model"``).
    """
    valid = [r for r in results if r.get(prediction_key) is not None]
    correct = sum(1 for r in valid if r[label_key] == r[prediction_key])
    accuracy = correct / len(valid) if valid else 0.0

    resolved = (
        labels
        if labels is not None
        else _derive_labels(valid, label_key, prediction_key)
    )
    per_class: dict[str, dict] = {}
    for label in resolved:
        tp = sum(
            1 for r in valid if r[label_key] == label and r[prediction_key] == label
        )
        fp = sum(
            1 for r in valid if r[label_key] != label and r[prediction_key] == label
        )
        fn = sum(
            1 for r in valid if r[label_key] == label and r[prediction_key] != label
        )
        precision = tp / (tp + fp) if (tp + fp) else 0.0
        recall = tp / (tp + fn) if (tp + fn) else 0.0
        per_class[label] = {
            "precision": round(precision, 4),
            "recall": round(recall, 4),
            "true_positives": tp,
            "false_positives": fp,
            "false_negatives": fn,
        }

    metrics: dict = {
        "total": len(results),
        "valid": len(valid),
        "errors": len(results) - len(valid),
        "accuracy": round(accuracy, 4),
        "per_class": per_class,
        "misclassifications": [r for r in valid if r[label_key] != r[prediction_key]],
    }
    for field in group_by:
        metrics[f"per_{field}"] = _group_accuracy(
            valid, field, label_key, prediction_key
        )
    return metrics


def run_eval(
    items: Iterable[dict],
    predict: Callable[[dict], dict],
    output_dir: str | Path,
    *,
    label_key: str = "label",
    prediction_key: str = "prediction",
    group_by: Iterable[str] = (),
    metadata: dict | None = None,
) -> dict:
    """Run ``predict`` over each item, score the results, and write them out.

    ``predict(item)`` returns a dict of fields to record for that item, including
    the predicted label under ``prediction_key``. If it raises, the row is
    recorded with ``prediction_key=None`` and an ``error`` field (counted as an
    error, not a misclassification). Writes ``results_<ts>.json`` and
    ``metrics_<ts>.json`` to ``output_dir`` and returns the metrics dict (with any
    ``metadata`` merged in).
    """
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    results: list[dict] = []
    for item in items:
        try:
            predicted = predict(item)
        except Exception as exc:
            logger.error("prediction failed for %r: %s", item, exc)
            predicted = {prediction_key: None, "error": str(exc)}
        results.append({**item, **predicted})

    metrics = compute_metrics(
        results,
        label_key=label_key,
        prediction_key=prediction_key,
        group_by=group_by,
    )
    if metadata:
        metrics.update(metadata)

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    (output_dir / f"results_{timestamp}.json").write_text(
        json.dumps(results, indent=2, default=str), encoding="utf-8"
    )
    (output_dir / f"metrics_{timestamp}.json").write_text(
        json.dumps(metrics, indent=2, default=str), encoding="utf-8"
    )
    return metrics
