"""Replay an RC4 condition or score a manifest-matched external submission."""
import argparse
from collections import defaultdict
import csv
import gzip
from hashlib import file_digest
import json
import math
from pathlib import Path

SCORERS = {"B0": ("B0_max_cosine", "b0_max_cosine"), "B1": ("B1_margin", "b1_margin"),
           "B2": ("B2_hardness_max_median", "b2_hardness"), "B3": ("B3_caar", "b3_caar")}
RESULTS = Path("results/herblens_final_v1")


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8"))


def file_rows(path, zipped=False):
    opener = gzip.open if zipped else open
    with opener(path, "rt", encoding="utf-8-sig", newline="") as stream:
        yield from csv.DictReader(stream)


def manifest_condition(root, tier, session, split):
    manifest = read_json(root / "manifests" / f"herblens_final_v1_tier{tier}.json")
    schedule = {r["session_id"] for r in manifest["session_schedule"]}
    if session not in schedule:
        raise ValueError(f"Session {session} absent from T{tier}")
    known = [r for r in manifest["known_queries"][split] if r["session_id"] <= session]
    unseen = manifest["unknown_cohorts"][split]["samples"]
    return {r["sha256"]: str(r["speciesKey"]) for r in known}, {r["sha256"] for r in unseen}


def metrics(known, unknown, threshold):
    """Inputs are (confidence, correct) pairs for known images and scores for unknown images."""
    counts = defaultdict(lambda: [0, 0, 0])
    accepted_known = accepted_unknown = correct_accepted = correct_total = 0
    for confidence, correct in known:
        counts[confidence][1] += 1
        counts[confidence][2] += correct
        correct_total += correct
        accepted_known += confidence >= threshold
        correct_accepted += correct and confidence >= threshold
    for confidence in unknown:
        counts[confidence][0] += 1
        accepted_unknown += confidence >= threshold
    cum_known = cum_correct = auc_roc2 = auc_oscr2 = 0
    for score in sorted(counts, reverse=True):
        n_unknown, n_known, n_correct = counts[score]
        auc_roc2 += n_unknown * (2 * cum_known + n_known)
        auc_oscr2 += n_unknown * (2 * cum_correct + n_correct)
        cum_known += n_known
        cum_correct += n_correct
    denominator = 2 * len(known) * len(unknown)
    return dict(auoscr=auc_oscr2 / denominator, auroc=auc_roc2 / denominator,
                top1=correct_total / len(known), ufar=accepted_unknown / len(unknown),
                known_coverage=accepted_known / len(known),
                selective_accuracy=correct_accepted / accepted_known if accepted_known else None,
                n_known=len(known), n_unknown=len(unknown))


def collect(source, known_labels, unknown_ids):
    known, unknown = [], []
    seen = set()
    species = set(known_labels.values())
    for sha, prediction, confidence in source:
        score = float(confidence)
        if sha in seen or prediction not in species or not math.isfinite(score):
            raise ValueError(f"Duplicate SHA, unseen predicted species, or non-finite confidence: {sha}")
        seen.add(sha)
        if sha in known_labels:
            known.append((score, prediction == known_labels[sha]))
        elif sha in unknown_ids:
            unknown.append(score)
        else:
            raise ValueError(f"Row not in the requested benchmark split/session: {sha}")
    if seen != known_labels.keys() | unknown_ids:
        raise ValueError("Missing images in the requested benchmark split/session")
    return known, unknown


def calibrate(unknown):
    # Exclude the first outlier beyond the allowed count, including its whole tie block.
    ordered = sorted(unknown, reverse=True)
    return math.nextafter(ordered[len(ordered) // 10], math.inf)


def checksum(path):
    with path.open("rb") as stream:
        return file_digest(stream, "sha256").hexdigest()


def split_submission(root, tier, session, split, path):
    labels, outliers = manifest_condition(root, tier, session, split)
    return collect(((r["image_sha256"], r["predicted_species_key"], r["confidence"])
                    for r in file_rows(path)), labels, outliers)


def options(args):
    return args.tier, args.episode, args.shot, args.session, args.method


def replay(args):
    labels, outliers = manifest_condition(args.rc4, args.tier, args.session, "EVAL")
    scorer_name, suffix = SCORERS[args.scorer]
    path = args.rc4 / RESULTS

    def matches(r):
        key = (int(r["tier"]), r["episode_id"], int(r["shot"]), int(r["session_id"]), r["method"])
        return key == options(args)

    filtered = [r for r in file_rows(path / "osr_metrics.csv") if matches(r)
                and r["scorer"] == scorer_name and r["subgroup"] == "all_plantae_ood"]
    if len(filtered) != 1:
        raise ValueError("Expected exactly one archived OSR condition")
    ref = filtered[0]
    threshold = float.fromhex(ref["tau_hex"])

    def predictions():
        for r in file_rows(path / "per_image_predictions.csv.gz", zipped=True):
            if matches(r) and r["ood_subgroup"] != "non_plant_fungi":
                confidence = r[f"score_{suffix}"]
                if (float(confidence) >= threshold) != (r[f"accepted_{suffix}"] == "True"):
                    raise ValueError("Archived acceptance differs from the hex threshold")
                yield r["image_sha256"], r["pred_speciesKey"], confidence

    values = metrics(*collect(predictions(), labels, outliers), threshold)
    closed = [r for r in file_rows(path / "closed_set_sessions.csv") if matches(r)]
    if len(closed) != 1:
        raise ValueError("Expected exactly one archived closed-set condition")
    for name, value in values.items():
        expected = closed[0]["micro_top1"] if name == "top1" else ref[name]
        if value is None:
            if expected not in ("", "0.0", "0"):
                raise ValueError(f"Archived {name} should be undefined")
        elif not math.isclose(value, float(expected), rel_tol=0, abs_tol=1e-11):
            raise ValueError(f"Archived {name} differs: computed {value}, reference {expected}")
    return dict(**values, threshold_hex=threshold.hex(), verified_reference=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--rc4", type=Path, required=True, help="Extracted immutable RC4 root")
    parser.add_argument("--tier", type=int, choices=(100, 200, 500), required=True)
    parser.add_argument("--session", type=int, required=True)
    sub = parser.add_subparsers(dest="action", required=True)
    archived = sub.add_parser("replay")
    archived.add_argument("--episode", choices=("E1", "E2", "E3", "E4", "E5"), required=True)
    archived.add_argument("--shot", type=int, choices=(1, 5, 10), required=True)
    archived.add_argument("--method", choices=("simplecil", "teen"), required=True)
    archived.add_argument("--scorer", choices=SCORERS, required=True)
    dev = sub.add_parser("calibrate")
    dev.add_argument("cal_csv", type=Path)
    dev.add_argument("lock", type=Path)
    test = sub.add_parser("evaluate")
    test.add_argument("eval_csv", type=Path)
    test.add_argument("lock", type=Path)
    for command in (dev, test):
        command.add_argument("--episode", choices=("E1", "E2", "E3", "E4", "E5"), required=True)
        command.add_argument("--shot", type=int, choices=(1, 5, 10), required=True)
        command.add_argument("--submission-id", required=True, help="Versioned identifier of your scorer and bank")
    args = parser.parse_args()
    if args.action != "replay":
        condition = dict(tier=args.tier, session=args.session, episode=args.episode, shot=args.shot,
                         submission_id=args.submission_id,
                         rc4_index_sha256=checksum(args.rc4 / "SHA256SUMS"))
    if args.action == "replay":
        result = replay(args)
    elif args.action == "calibrate":
        known, unknown = split_submission(args.rc4, args.tier, args.session, "CAL", args.cal_csv)
        threshold = calibrate(unknown)
        result = dict(**condition, cal_predictions_sha256=checksum(args.cal_csv), threshold_hex=threshold.hex(),
                      calibrated_on="CAL", target_ufar=0.10, **metrics(known, unknown, threshold))
        with args.lock.open("x", encoding="utf-8") as stream:
            json.dump(result, stream, indent=2, allow_nan=False)
    else:
        lock = read_json(args.lock)
        if (any(lock.get(k) != v for k, v in condition.items()) or lock["calibrated_on"] != "CAL"
                or lock["target_ufar"] != 0.10 or not 0 <= lock["ufar"] <= 0.10):
            raise ValueError("Invalid CAL lock for this tier/session")
        threshold = float.fromhex(lock["threshold_hex"])
        if math.isnan(threshold):
            raise ValueError("Invalid locked threshold")
        known, unknown = split_submission(args.rc4, args.tier, args.session, "EVAL", args.eval_csv)
        result = dict(**metrics(known, unknown, threshold), threshold_hex=threshold.hex())
    print(json.dumps(result, indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
