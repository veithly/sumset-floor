import random
import unittest
from collections import Counter
from itertools import combinations, product
from math import comb

from sumset_floor import certify


def count(xs, r, banned):
    sums = Counter(a + b for a, b in combinations(xs, 2))
    return sum(n >= r and t not in banned for t, n in sums.items())


class Tests(unittest.TestCase):
    def test_all_binary_colorings(self):
        xs = list(range(-7, 7))
        banned = {-1, 3}
        cert = certify(xs, multiplicity=1, forbidden=banned, method="profile")
        self.assertGreater(cert.guaranteed, 0)
        for coloring in product(range(2), repeat=len(xs)):
            classes = [[x for x, c in zip(xs, coloring) if c == b] for b in (0, 1)]
            self.assertGreaterEqual(max(count(s, 1, banned) for s in classes),
                                    cert.guaranteed)

    def test_every_majority_subset(self):
        # Choosing all subsets also checks an adversary selecting a single class.
        xs = list(range(-4, 9))
        for r in (1, 2, 3):
            for colors in (1, 2, 3):
                banned = {-3, -1, 0, 11}
                lo = certify(xs, colors, multiplicity=r, forbidden=banned)
                hi = certify(xs, colors, multiplicity=r, forbidden=banned, method="profile")
                self.assertLessEqual(lo.guaranteed, hi.guaranteed)
                self.assertEqual(comb(hi.class_size, 2), hi.pair_count)
                for subset in combinations(xs, hi.class_size):
                    self.assertGreaterEqual(count(subset, r, banned), hi.guaranteed)

    def test_profile_with_outlier(self):
        xs = [*range(30), 10**100]
        self.assertEqual(certify(xs, forbidden=[29]).guaranteed, 0)
        result = certify(xs, forbidden=[29], method="profile")
        self.assertEqual((result.baseline, result.guaranteed), (94, 4))

    def test_randomized_bound_and_invariance(self):
        rng = random.Random(937)
        nonzero = 0
        for _ in range(600):
            xs = rng.sample(range(-40, 44), rng.randrange(6, 83))
            colors = rng.randrange(1, 6)
            r = rng.randrange(1, 5)
            banned = set(rng.sample(range(-84, 90), 9))
            options = dict(multiplicity=r, forbidden=banned)
            cert = certify(xs, colors, method="profile", **options)
            coarse = certify(xs, colors, **options)
            self.assertGreaterEqual(cert.guaranteed, coarse.guaranteed)
            nonzero += cert.guaranteed > 0
            sample = rng.sample(xs, cert.class_size)
            self.assertGreaterEqual(count(sample, r, banned), cert.guaranteed)
            scale = rng.choice((-101, -7, 2, 30))
            shift = 2**125
            transform = [scale*x + shift for x in xs]
            opts = dict(multiplicity=r, forbidden=[scale*t + 2*shift for t in banned])
            self.assertEqual(certify(transform, colors, **opts), coarse)
            self.assertEqual(certify(transform, colors, method="profile", **opts), cert)
        self.assertGreater(nonzero, 100)

    def test_validation_and_boundaries(self):
        for xs in ([], [1], [1]*20, [1, 2]):
            self.assertEqual(certify(xs).guaranteed, 0)
        self.assertEqual(certify([1, 2] * 2, colors=1, multiplicity=1).guaranteed, 1)
        self.assertEqual(certify([1, 2], 1, multiplicity=1, forbidden=[3, 3]).guaranteed, 0)
        for bad in (True, 1.5, "1"):
            with self.assertRaises(TypeError):
                certify([bad])
            with self.assertRaises(TypeError):
                certify([], colors=bad)
        for opts in (dict(colors=0), dict(multiplicity=-1), dict(method="none")):
            with self.assertRaises(ValueError):
                certify([], **opts)


if __name__ == "__main__":
    unittest.main()
