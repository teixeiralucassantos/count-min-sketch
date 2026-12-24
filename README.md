# count-min-sketch

A count-min sketch - a probabilistic structure for estimating
item frequencies in a stream using sublinear space - built
entirely from scratch.

## Decisions worth knowing

- **Taking the minimum across rows is what guarantees the
  estimate never falls below the true count** - each row's
  counter can be inflated by unrelated items colliding into the
  same column via that row's hash function, but it can never be
  *deflated* below the true count (every `add` only ever
  increments), so the smallest of the `depth` row estimates is the
  tightest available upper bound.
- **Each row uses a different salted hash** (`f"{row}:{item}"`
  hashed with SHA-256) rather than `depth` independently designed
  hash functions - this is simpler to implement correctly while
  still giving each row a different, effectively independent
  mapping of items to columns.
- **`for_accuracy(epsilon, delta)` sizes the sketch from the
  standard formulas** `width = ceil(e / epsilon)` and `depth =
  ceil(ln(1 / delta))` - with those dimensions, the probability
  that the estimate overshoots the true count by more than
  `epsilon * total_count` is at most `delta`.

## Usage

```python
from count_min_sketch import CountMinSketch

sketch = CountMinSketch.for_accuracy(epsilon=0.01, delta=0.01)
for request_key in incoming_requests:
    sketch.add(request_key)

sketch.estimate_count("key-42")   # an upper-bound estimate of how often "key-42" appeared
```

## Tests

`pytest` (7 tests) plus an end-to-end demo: an API-request-
tracking scenario, a no-collision exactness case, and 20 random
item streams (2000 items each) matched against an independent
Python `Counter`, checking both that estimates never underestimate
and that they stay within the theoretical `epsilon * total_count`
error bound.

- `test_many_random_streams_never_underestimate_and_stay_within_error_bound`
  is the strongest available correctness check - confirming the
  sketch's two defining guarantees (never underestimates, bounded
  overestimation) hold across many random streams, not just a
  hand-picked example.

## Known limitations

- No support for removing or decrementing counts (a "count-min
  sketch with conservative update" or a separate decaying variant
  would be needed for that, which this project does not
  implement).
- Only string items are supported directly; other hashable types
  would need to be converted to a string (or bytes) first.
