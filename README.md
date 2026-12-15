# sumset-floor

How many repeated pair sums can one color always produce, no matter how a
finite set of integer labels is colored? This Python module gives a
**guaranteed lower bound** without trying any colorings.

Use Python 3.10+ and the standard library. Copy `sumset_floor.py` next to your
script. No installation or runtime dependencies are required.

```pycon
>>> from sumset_floor import certify
>>> certify(range(30), forbidden={29})
Certificate(class_size=15, pair_count=105, baseline=63, guaranteed=7)
>>> data = [*range(30), 10**100]
>>> certify(data, forbidden={29}).guaranteed
0
>>> certify(data, forbidden={29}, method="profile").guaranteed
4

```

The last result means that **one color alone** always provides at least
four allowed sums, each formed by at least two distinct pairs. It need
not be the first color. Different sums may use overlapping sets of labels.
A zero bound is inconclusive, not a counterexample.

## Contract and cost

`certify(labels, colors=2, *, multiplicity=2, forbidden=(), method="lattice")`

* Inputs are finite iterables of integers. Duplicate labels collapse into a
  single value. Negative and arbitrarily large integers are supported.
* A pair is unordered and must use **different** labels. Both labels must
  have the selected color. Thresholds and color counts are positive integers.
* `lattice` scans the distinct values and exclusions to bound the possible
  sum slots using their common spacing. Its operation count is linear apart
  from integer arithmetic and set construction; it never allocates an array
  the size of the numeric span.
* `profile` counts every pair of labels, then sorts the usable extra capacities
  of the resulting sums. For N values and D distinct sums it takes
  O(N² + D log D) operations and O(N + D) space, plus excluded-set storage.
  Use it when outliers or gaps defeat the fast estimate.

## Why the guarantee holds

One class contains at least m = ceil(N / colors) labels. Pick exactly m
of them: their m(m−1)/2 pairs must land somewhere. A sum has at most
floor(m/2) pairs, because a given label has only one possible partner.
The profile method further caps that number by the total pairs in the input
with this sum. A forbidden sum can absorb its full capacity; an allowed sum
can absorb at most multiplicity−1 pairs before it counts. Summing those caps
gives the baseline. For the excess, spend the largest remaining capacities
first. The number needed is a lower bound on the qualifying sums. The
lattice method uses a single uniform capacity for all possible slots.
When no sum can reach the requested threshold, the reported baseline is the
pair total. The certificate is not an optimal coloring or a claim of tightness.

## Verification

Run `python -m unittest -q` and `python -m doctest README.md`. Tests include
every binary coloring of 14 labels, complete fixed-size subset checks,
and 600 seeded affine-invariance and differential trials.

MIT licensed.
