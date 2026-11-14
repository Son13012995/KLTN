"""Independently recompute saved temporal support with greedy constrained matching.

The experiment enumerates embeddings. This verifier instead matches the earliest
event satisfying each position's label and time bounds. With fixed per-position
bounds and no inter-event constraints, earliest matching leaves the largest
suffix, so this independently checks existence of a qualifying embedding.
"""
from __future__ import annotations

import sys as _layout_sys
from pathlib import Path as _LayoutPath
_layout_root = next(p for p in _LayoutPath(__file__).resolve().parents if (p / "project_layout.py").is_file())
if str(_layout_root) not in _layout_sys.path: _layout_sys.path.insert(0, str(_layout_root))
from project_layout import historical_json as _layout_json

import argparse
import csv
import hashlib
import json
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def matches(pattern: list[int], visits: list[dict], lower: list[float] | None = None,
            upper: list[float] | None = None) -> bool:
    position = 0
    for visit in visits:
        if visit["place"] != pattern[position]:
            continue
        if lower is not None and upper is not None:
            arrival, duration = visit["arrival_minutes"], visit["duration_minutes"]
            j = 2 * position
            if not (lower[j] - 1e-6 <= arrival <= upper[j] + 1e-6 and
                    lower[j + 1] - 1e-6 <= duration <= upper[j + 1] + 1e-6):
                continue
        position += 1
        if position == len(pattern):
            return True
    return False


def read_csv(path: Path) -> list[dict[str, str]]:
    with path.open(encoding="utf-8", newline="") as handle:
        return list(csv.DictReader(handle))


def check_close(actual: float, expected: float, description: str) -> None:
    if not math.isclose(actual, expected, rel_tol=1e-10, abs_tol=1e-9):
        raise AssertionError(f"{description}: recomputed {actual}, saved {expected}")


def consistency(s: float, m: float) -> float:
    return min(s, m) / max(s, m) if max(s, m) else 1.0


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output-dir", type=Path, default=ROOT / "outputs_temporal_legacy_cohort")
    args = parser.parse_args()
    output = args.output_dir
    manifest = _layout_json.loads((output / "audit.json").read_text(encoding="utf-8"))
    if digest(ROOT / "run_temporal_reference.py") != manifest["code_sha256"]:
        raise AssertionError("Experiment script differs from saved provenance")
    for name, expected in manifest["module_sha256"].items():
        if digest(ROOT / "src" / "lpmine" / name) != expected:
            raise AssertionError(f"Module changed since experiment: {name}")
    users = {r["user"]: r for r in _layout_json.loads((output / "users.json").read_text(encoding="utf-8"))}
    cache_dir = Path(manifest["config"]["cache_dir"])
    daily = {}
    for uid, user in users.items():
        path = cache_dir / f"{uid}_v3_{user['source_key'][:16]}.json"
        payload = _layout_json.loads(path.read_text(encoding="utf-8"))
        recomputed_key = hashlib.sha256(json.dumps(payload["configuration"], sort_keys=True).encode()).hexdigest()
        if recomputed_key != user["source_key"]:
            raise AssertionError(f"Cache configuration identity mismatch for {uid}")
        daily[uid] = payload["daily_visits"]
    models = _layout_json.loads((output / "models.json").read_text(encoding="utf-8"))
    grouped = {}
    for model in models:
        if "error" in model or not model["certified_optimal"]:
            raise AssertionError("Cannot verify complete certified run with failed/uncertified models")
        uid, threshold, pattern = model["user"], model["threshold"], model["pattern"]
        lower, upper = model["lower_minutes"], model["upper_minutes"]
        if len(lower) != 2 * len(pattern) or len(upper) != len(lower):
            raise AssertionError("Temporal dimension mismatch")
        if any(lo > hi for lo, hi in zip(lower, upper, strict=True)):
            raise AssertionError("Inverted box bounds")
        objective = sum(hi - lo for lo, hi in zip(lower, upper, strict=True))
        check_close(objective, model["objective_minutes"], "Box objective")
        user = users[uid]
        train = [daily[uid][d] for d in user["train_dates"]]
        test = [daily[uid][d] for d in user["test_dates"]]
        if set(user["train_dates"]) & set(user["test_dates"]):
            raise AssertionError("Train and test dates overlap")
        train_count = sum(matches(pattern, visits, lower, upper) for visits in train)
        test_count = sum(matches(pattern, visits, lower, upper) for visits in test)
        required = math.ceil(threshold * len(train) - 1e-12)
        if train_count < required or required != model["required_days"]:
            raise AssertionError("Saved temporal box does not meet declared support")
        if train_count != model["fitted_days"] or test_count != model["test_matched_days"]:
            raise AssertionError(f"Independent match counts differ for {uid}/{pattern}")
        symbolic_train = sum(matches(pattern, visits) for visits in train) / len(train)
        symbolic_test = sum(matches(pattern, visits) for visits in test) / len(test)
        grouped.setdefault((uid, threshold), []).append((consistency(symbolic_train, symbolic_test),
                                                        consistency(train_count / len(train), test_count / len(test))))
    per_user = read_csv(output / "per_user.csv")
    for row in per_user:
        values = grouped[(row["user"], float(row["threshold"]))]
        if len(values) != int(row["patterns"]):
            raise AssertionError("Per-user pattern count mismatch")
        for j, metric in enumerate(("symbolic_predictability", "temporal_predictability")):
            check_close(sum(v[j] for v in values) / len(values), float(row[metric]), metric)
    for row in read_csv(output / "summary.csv"):
        group = [r for r in per_user if float(r["threshold"]) == float(row["threshold"])]
        denominator = sum(int(r["weight_days"]) for r in group)
        if len(group) != int(row["users"]) or len(group) != int(row["certified_users"]):
            raise AssertionError("User aggregate mismatch")
        for metric in ("symbolic_predictability", "temporal_predictability"):
            value = sum(float(r[metric]) * int(r["weight_days"]) for r in group) / denominator
            check_close(value, float(row[f"certified_{metric}"]), "Aggregate " + metric)
    receipt = {"status": "Verified within temporal-reference scope; exact paper reproduction still unverified",
               "users": len(users), "models": len(models), "per_user_rows": len(per_user),
               "method": "Greedy bound-constrained matching independent of embedding enumeration",
               "verification_script_sha256": digest(Path(__file__)),
               "artifact_sha256": {name: digest(output / name) for name in
                                   ("audit.json", "users.json", "models.json", "per_user.csv", "summary.csv")}}
    (output / "verification.json").write_text(json.dumps(receipt, indent=2), encoding="utf-8")
    print(json.dumps(receipt, indent=2))


if __name__ == "__main__":
    main()
