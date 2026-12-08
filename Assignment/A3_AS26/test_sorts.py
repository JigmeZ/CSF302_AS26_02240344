import random
import unittest

from sorts import quicksort_basic, quicksort_improved


class SortingTests(unittest.TestCase):
    def test_required_edge_cases(self):
        cases = [
            [],
            [7],
            [5, 5, 5, 5],
            [1, 2, 3, 4, 5],
            [5, 4, 3, 2, 1],
            [0, -4, 8, -1, 3, -4],
        ]
        algorithms = (quicksort_basic, quicksort_improved)

        for algorithm in algorithms:
            for case in cases:
                with self.subTest(algorithm=algorithm.__name__, case=case):
                    values = case.copy()
                    result = algorithm(values)
                    self.assertIsNone(result)
                    self.assertEqual(values, sorted(case))

    def test_500_random_lists_against_sorted(self):
        generator = random.Random(302)
        algorithms = (quicksort_basic, quicksort_improved)

        for algorithm in algorithms:
            for _ in range(500):
                original = [
                    generator.randint(-1000, 1000)
                    for _ in range(generator.randint(0, 100))
                ]
                values = original.copy()
                algorithm(values)
                self.assertEqual(values, sorted(original))

    def test_improved_handles_large_duplicate_input(self):
        values = [index % 10 for index in range(20_000, 0, -1)]
        quicksort_improved(values)
        self.assertEqual(values, sorted(values))

    def test_improved_rejects_non_positive_cutoff(self):
        with self.assertRaises(ValueError):
            quicksort_improved([2, 1], cutoff=0)


if __name__ == "__main__":
    unittest.main()
