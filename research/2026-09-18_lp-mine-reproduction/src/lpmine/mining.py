from __future__ import annotations

from collections import defaultdict
from dataclasses import dataclass
from math import ceil, sqrt
from statistics import pstdev


Pattern = tuple[int, ...]


@dataclass(frozen=True)
class PatternStat:
    pattern: Pattern
    support_count: int
    support: float


def is_subsequence(pattern: Pattern, sequence: list[int] | Pattern) -> bool:
    if not pattern:
        return True
    pos = 0
    for item in sequence:
        if item == pattern[pos]:
            pos += 1
            if pos == len(pattern):
                return True
    return False


def support_count(pattern: Pattern, sequences: list[list[int]]) -> int:
    return sum(1 for seq in sequences if is_subsequence(pattern, seq))


def support(pattern: Pattern, sequences: list[list[int]]) -> float:
    return support_count(pattern, sequences) / len(sequences) if sequences else 0.0


def mine_frequent_sequences(
    sequences: list[list[int]],
    min_support: float,
    max_length: int = 0,
) -> dict[Pattern, int]:
    """Prefix-projected sequential miner for existence support per sequence.

    A projected entry stores the earliest suffix position for the current prefix.
    That is sufficient for existence-based subsequence support because the earliest
    embedding leaves the largest suffix for every possible extension.
    """
    if not 0 < min_support <= 1:
        raise ValueError("min_support must be in (0, 1]")
    if max_length < 0:
        raise ValueError("max_length must be nonnegative; 0 means unlimited")
    if not sequences:
        return {}
    min_count = max(1, ceil(min_support * len(sequences) - 1e-12))
    # A frequent pattern cannot be longer than the min_count-th longest row.
    length_bound = sorted((len(seq) for seq in sequences), reverse=True)[min_count - 1]
    if max_length:
        length_bound = min(length_bound, max_length)
    result: dict[Pattern, int] = {}

    def grow(prefix: Pattern, projected: list[tuple[int, int]]) -> None:
        if len(prefix) >= length_bound:
            return
        counts: dict[int, int] = defaultdict(int)
        for seq_idx, start in projected:
            for item in set(sequences[seq_idx][start:]):
                counts[item] += 1
        for item in sorted(item for item, count in counts.items() if count >= min_count):
            new_prefix = prefix + (item,)
            new_projected: list[tuple[int, int]] = []
            for seq_idx, start in projected:
                seq = sequences[seq_idx]
                try:
                    found_at = seq.index(item, start)
                except ValueError:
                    continue
                new_projected.append((seq_idx, found_at + 1))
            result[new_prefix] = len(new_projected)
            grow(new_prefix, new_projected)

    grow((), [(idx, 0) for idx in range(len(sequences))])
    return result


def closed_patterns(pattern_counts: dict[Pattern, int]) -> dict[Pattern, int]:
    """Filter closure within the supplied set; full closure needs a full mined set."""
    by_count: dict[int, list[Pattern]] = defaultdict(list)
    for pattern, count in pattern_counts.items():
        by_count[count].append(pattern)

    closed: dict[Pattern, int] = {}
    for count, group in by_count.items():
        ordered = sorted(group, key=lambda p: (-len(p), p))
        longer: list[Pattern] = []
        for pattern in ordered:
            if not any(len(superpattern) > len(pattern) and is_subsequence(pattern, superpattern) for superpattern in longer):
                closed[pattern] = count
            longer.append(pattern)
    return closed


def chronological_blocks(sequences: list[list[int]], block_count: int) -> list[list[list[int]]]:
    if block_count <= 1 or len(sequences) <= 1:
        return [sequences]
    k = min(block_count, len(sequences))
    blocks: list[list[list[int]]] = []
    for i in range(k):
        lo = i * len(sequences) // k
        hi = (i + 1) * len(sequences) // k
        blocks.append(sequences[lo:hi])
    return [block for block in blocks if block]


def stability_score(
    pattern: Pattern,
    train_sequences: list[list[int]],
    block_count: int = 3,
    penalty: float = 0.35,
) -> tuple[float, float, float]:
    global_support = support(pattern, train_sequences)
    block_supports = [support(pattern, block) for block in chronological_blocks(train_sequences, block_count)]
    variability = pstdev(block_supports) if len(block_supports) > 1 else 0.0
    return global_support - penalty * variability, global_support, variability


def cv_generalization_score(
    pattern: Pattern,
    train_sequences: list[list[int]],
    block_count: int = 4,
) -> tuple[float, float, float]:
    """Estimate support generalization using blocked cross-validation.

    Each chronological block is held out once. The paper's predictability metric
    is computed between the remaining training blocks and the held-out block.
    The final score balances consistency with prevalence so rare-but-accidentally
    stable candidates do not dominate.
    """
    blocks = chronological_blocks(train_sequences, block_count)
    global_support = support(pattern, train_sequences)
    fold_scores: list[float] = []
    for idx, validation in enumerate(blocks):
        fit = [seq for j, block in enumerate(blocks) if j != idx for seq in block]
        if not fit or not validation:
            continue
        fold_scores.append(predictability(support(pattern, fit), support(pattern, validation)))
    cv_predictability = sum(fold_scores) / len(fold_scores) if fold_scores else 0.0
    score = cv_predictability * sqrt(max(global_support, 0.0))
    return score, cv_predictability, global_support


def predictability(train_support: float, test_support: float) -> float:
    denom = max(train_support, test_support)
    if denom <= 0.0:
        return 1.0
    return 1.0 - abs(train_support - test_support) / denom


def mean_predictability(patterns: list[Pattern], train: list[list[int]], test: list[list[int]]) -> float:
    if not patterns:
        return float("nan")
    values = [predictability(support(p, train), support(p, test)) for p in patterns]
    return sum(values) / len(values)


def select_stability_matched(
    candidates: list[Pattern],
    train: list[list[int]],
    target_count: int,
    threshold: float,
    candidate_floor: float,
    block_count: int,
    penalty: float,
) -> list[Pattern]:
    if target_count <= 0:
        return []
    pool_floor = max(candidate_floor, threshold * 0.5)
    scored: list[tuple[float, float, float, Pattern]] = []
    for pattern in candidates:
        score, global_support, variability = stability_score(pattern, train, block_count, penalty)
        if global_support + 1e-12 < pool_floor:
            continue
        scored.append((score, global_support, -variability, pattern))
    scored.sort(reverse=True)
    return [item[-1] for item in scored[:target_count]]


def select_cv_generalized_matched(
    candidates: list[Pattern],
    train: list[list[int]],
    target_count: int,
    threshold: float,
    candidate_floor: float,
    block_count: int = 4,
) -> list[Pattern]:
    if target_count <= 0:
        return []
    pool_floor = max(candidate_floor, threshold * 0.5)
    scored: list[tuple[float, float, float, Pattern]] = []
    for pattern in candidates:
        score, cv_pred, global_support = cv_generalization_score(pattern, train, block_count)
        if global_support + 1e-12 < pool_floor:
            continue
        scored.append((score, cv_pred, global_support, pattern))
    scored.sort(reverse=True)
    return [item[-1] for item in scored[:target_count]]


def select_cv_representatives(
    baseline_patterns: list[Pattern],
    train: list[list[int]],
    retention: float = 0.25,
    block_count: int = 4,
) -> list[Pattern]:
    """Keep a compact representative subset ranked only with training data."""
    if not 0 < retention <= 1:
        raise ValueError("retention must be in (0, 1]")
    if block_count < 2:
        raise ValueError("block_count must be at least 2")
    if not baseline_patterns:
        return []
    keep = max(1, int(len(baseline_patterns) * retention + 0.999999999))
    scored: list[tuple[float, float, float, Pattern]] = []
    for pattern in baseline_patterns:
        score, cv_pred, global_support = cv_generalization_score(pattern, train, block_count)
        scored.append((cv_pred, score, global_support, pattern))
    scored.sort(reverse=True)
    return [item[-1] for item in scored[:keep]]

