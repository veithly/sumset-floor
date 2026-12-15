"""Guaranteed numbers of repeated sums under an arbitrary coloring.

Only distinct labels and unordered pairs of different labels are used.
All calculations use unbounded integer arithmetic.
"""
from collections import Counter
from dataclasses import dataclass
from itertools import combinations
from math import gcd


@dataclass(frozen=True)
class Certificate:
    """Pair-capacity lower bound. A zero guarantee is inconclusive."""

    class_size: int
    pair_count: int
    baseline: int
    guaranteed: int


def _integers(values, name):
    result = set()
    for item in values:
        if type(item) is not int:
            raise TypeError(f"{name} must contain integers")
        result.add(item)
    return result


def certify(labels, colors=2, *, multiplicity=2, forbidden=(), method="lattice"):
    """Find a lower bound for at least one color class, without a coloring.

    Repeated inputs are treated as a single label. Multiplicity is the
    required number of different unordered, unequal-label pairs per sum.
    method='profile' uses quadratic work for a tighter capacity bound.
    """
    for name, number in (("colors", colors), ("multiplicity", multiplicity)):
        if type(number) is not int:
            raise TypeError(f"{name} must be an integer")
        if number < 1:
            raise ValueError(f"{name} must be positive")
    if method not in ("lattice", "profile"):
        raise ValueError("method must be 'lattice' or 'profile'")
    values = _integers(labels, "labels")
    banned = _integers(forbidden, "forbidden")
    size = (len(values) + colors - 1) // colors
    total = size * (size - 1) // 2
    capacity = size // 2
    if capacity < multiplicity:
        return Certificate(size, total, total, 0)
    low = multiplicity - 1
    if method == "lattice":
        left, right = min(values), max(values)
        step = 0
        for x in values:
            step = gcd(step, x - left)
        # Two different labels can't produce either doubled endpoint.
        slots = 2 * ((right - left) // step) - 1
        blocked = sum(2 * left < t < 2 * right and (t - 2 * left) % step == 0
                      for t in banned)
        baseline = blocked * capacity + (slots - blocked) * low
        excess = max(0, total - baseline)
        extra = capacity - low
        return Certificate(size, total, baseline, (excess + extra - 1) // extra)

    profile = Counter(x + y for x, y in combinations(values, 2))
    baseline = 0
    extra = []
    for t, count in profile.items():
        cap = min(count, capacity)
        base = cap if t in banned else min(low, cap)
        baseline += base
        if cap > base:
            extra.append(cap - base)
    remaining = total - baseline
    if remaining <= 0:
        return Certificate(size, total, baseline, 0)
    for required, increase in enumerate(sorted(extra, reverse=True), 1):
        remaining -= increase
        if remaining <= 0:
            return Certificate(size, total, baseline, required)
    raise AssertionError("insufficient total capacity for a subset of the given size")
