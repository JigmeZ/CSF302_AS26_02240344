# Assignment 3: Sorting Algorithms

## Overview

This assignment implements two in-place integer sorting algorithms:

- `quicksort_basic` uses Lomuto partitioning and the last item as its pivot.
- `quicksort_improved` uses randomized three-way partitioning and switches to
  insertion sort for small partitions.

## Tests

Run the unit tests with:

```text
python -m unittest
```

The tests cover empty and single-item lists, duplicates, sorted and reverse
sorted input, negative values, random lists, and a large duplicate-heavy list.

## Benchmarks

Run `python benchmark_sorts.py` to compare both implementations on random,
sorted, and duplicate-heavy input. The script writes CSV results and SVG
graphs in this folder. It also measures different insertion-sort cutoffs
against Python's built-in `sorted`.
