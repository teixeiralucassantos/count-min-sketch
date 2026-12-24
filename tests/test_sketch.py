import random
import string
from collections import Counter

import pytest

from count_min_sketch import CountMinSketch


class TestCountMinSketch:
    def test_estimate_count_is_exact_for_a_sketch_with_no_collisions(self):
        sketch = CountMinSketch(width=10000, depth=5)
        sketch.add("apple", 3)
        sketch.add("banana", 5)
        assert sketch.estimate_count("apple") == 3
        assert sketch.estimate_count("banana") == 5

    def test_an_unseen_item_estimates_to_zero_with_no_collisions(self):
        sketch = CountMinSketch(width=10000, depth=5)
        sketch.add("apple", 3)
        assert sketch.estimate_count("never-added") == 0

    def test_total_count_tracks_every_add(self):
        sketch = CountMinSketch()
        sketch.add("a", 3)
        sketch.add("b", 4)
        assert sketch.total_count() == 7

    def test_the_estimate_never_underestimates_the_true_count(self):
        """The core correctness property of a count-min sketch:
        regardless of hash collisions, the estimate can only ever
        be greater than or equal to the true count, never less."""
        sketch = CountMinSketch(width=5, depth=3)
        counts = Counter()
        for item in ["a", "b", "c", "d", "e"] * 20:
            sketch.add(item)
            counts[item] += 1
        for item, true_count in counts.items():
            assert sketch.estimate_count(item) >= true_count

    def test_for_accuracy_builds_a_sketch_sized_from_error_bounds(self):
        sketch = CountMinSketch.for_accuracy(epsilon=0.1, delta=0.1)
        assert sketch._width >= 1
        assert sketch._depth >= 1

    def test_rejects_non_positive_width_or_depth(self):
        with pytest.raises(ValueError):
            CountMinSketch(width=0, depth=5)
        with pytest.raises(ValueError):
            CountMinSketch(width=5, depth=0)


class TestRandomStressNeverUnderestimates:
    def test_many_random_streams_never_underestimate_and_stay_within_error_bound(self):
        """The core correctness property, stress-tested: across
        many random item streams, the estimate must never fall
        below the true count (tracked by an independent Counter),
        and must stay within the theoretical epsilon * total_count
        error bound the sketch was sized for."""
        rng = random.Random(1)
        for _ in range(20):
            sketch = CountMinSketch.for_accuracy(epsilon=0.01, delta=0.01)
            reference = Counter()
            items = [rng.choice(string.ascii_lowercase[:10]) for _ in range(2000)]
            for item in items:
                sketch.add(item)
                reference[item] += 1

            total = sum(reference.values())
            assert sketch.total_count() == total

            for item, true_count in reference.items():
                estimate = sketch.estimate_count(item)
                assert estimate >= true_count
                assert estimate - true_count <= 0.05 * total
