"""Check the archived endpoint predictions against RC4 and the recorded EVAL table."""
import argparse
import csv
import gzip
import importlib.util
import json
import math
from collections import defaultdict
from hashlib import file_digest
from pathlib import Path


def verify(rc4, companion, supplement):
    with (companion / "score_condition.py").open("rb") as f:
        scorer_sha = file_digest(f, "sha256").hexdigest()
    with (companion / "SHA256SUMS").open(encoding="utf-8") as f:
        if f"{scorer_sha}  score_condition.py" not in f.read().splitlines():
            raise ValueError("Companion scorer checksum mismatch")
    spec = importlib.util.spec_from_file_location("score_condition", companion / "score_condition.py")
    scorer = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(scorer)
    result_dir = supplement / "post_review_v2/artifacts/targeted_margin_r1"
    lock = json.loads((result_dir / "selection_lock.json").read_text(encoding="utf-8"))
    for split in ("select", "cal"):
        if scorer.checksum(result_dir / f"{split}.csv") != lock[f"{split}_sha256"]:
            raise ValueError(f"Invalid {split} digest")
    cal = {r["key"]: r for r in scorer.file_rows(result_dir / "cal.csv")}
    ref = {r["episode"]: r for r in scorer.file_rows(result_dir / "eval.csv")
           if (r["tier"], r["shot"], r["session"]) == ("500", "10", "33")}
    labels, unknown = scorer.manifest_condition(rc4, 500, 33, "EVAL")
    groups = defaultdict(list)
    with gzip.open(result_dir / "endpoint_predictions.csv.gz", "rt", newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            groups[row["episode"]].append(row)
    if set(groups) != set(ref) or set(ref) != {f"E{i}" for i in range(1, 6)}:
        raise ValueError("Unexpected endpoint episodes")
    for episode, records in groups.items():
        entry = ref[episode]
        if entry["tau_hex"] != cal[entry["key"]]["tau_hex"]:
            raise ValueError("EVAL threshold differs from CAL")
        tau = float.fromhex(entry["tau_hex"])
        for row in records:
            sha = row["image_sha256"]
            correct = str(labels[sha] == row["predicted_species"]) if sha in labels else ""
            if (correct != row["correct_top1"] or
                str(float(row["confidence"]) >= tau) != row["accepted"]):
                raise ValueError(f"Invalid archived label or acceptance in {episode}")
        predictions = ((r["image_sha256"], r["predicted_species"], r["confidence"]) for r in records)
        values = scorer.metrics(*scorer.collect(predictions, labels, unknown), tau)
        for name in ("auoscr", "top1", "ufar", "coverage", "selective_accuracy"):
            metric = "known_coverage" if name == "coverage" else name
            if not math.isclose(values[metric], float(entry[name]), rel_tol=0, abs_tol=1e-11):
                raise ValueError(f"Archived {name} differs in {episode}")
    print("Verified five stored metrics in all five primary episodes.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for key in ("rc4", "companion", "supplement"):
        parser.add_argument(key, type=Path)
    args = parser.parse_args()
    verify(args.rc4, args.companion, args.supplement)
