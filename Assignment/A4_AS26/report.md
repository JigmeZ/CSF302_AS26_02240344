# Assignment 4: Booking the Hall

## Overview

This assignment compares two greedy booking strategies with an optimal
weighted-interval scheduling solution:

- `greedy_earliest_finish` selects compatible bookings in earliest-finish
  order.
- `greedy_highest_fee` selects compatible bookings in highest-fee order.
- `best_schedule` uses dynamic programming to find a compatible schedule
  with maximum total fees.

The `brute_force` function checks all subsets and is intended for small inputs
(at most 15 bookings), including as a correctness reference.

## Tests

Run the unit tests with:

```text
python -m unittest
```

The tests cover the provided example, empty and back-to-back bookings,
overlapping requests, and randomized comparisons of dynamic programming
against brute force.
