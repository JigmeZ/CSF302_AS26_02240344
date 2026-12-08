import random
import unittest

from booking import (
    best_schedule,
    brute_force,
    greedy_earliest_finish,
    greedy_highest_fee,
)


class BookingTests(unittest.TestCase):
    def test_given_example(self):
        requests = [
            (9, 12, 3000),
            (10, 16, 8000),
            (13, 17, 4000),
            (12, 14, 2500),
            (16, 18, 2000),
        ]
        self.assertEqual(greedy_earliest_finish(requests), (7500, [0, 3, 4]))
        self.assertEqual(best_schedule(requests), (10000, [1, 4]))

    def test_required_edge_cases(self):
        cases = [
            ([], (0, [])),
            ([(2, 5, 7)], (7, [0])),
            ([(0, 4, 2), (1, 5, 8), (2, 6, 3)], (8, [1])),
            ([(0, 1, 2), (1, 2, 3), (2, 3, 4)], (9, [0, 1, 2])),
            ([(0, 2, 3), (2, 4, 5), (4, 6, 7)], (15, [0, 1, 2])),
        ]
        for requests, expected in cases:
            with self.subTest(requests=requests):
                self.assertEqual(best_schedule(requests), expected)
                self.assertEqual(brute_force(requests), expected)

    def test_dynamic_programming_matches_brute_force_on_500_random_inputs(self):
        generator = random.Random(302)
        for _ in range(500):
            requests = []
            for _ in range(generator.randint(0, 10)):
                start = generator.randint(0, 20)
                finish = generator.randint(start + 1, start + 8)
                fee = generator.randint(1, 100)
                requests.append((start, finish, fee))
            with self.subTest(requests=requests):
                self.assertEqual(best_schedule(requests)[0], brute_force(requests)[0])

    def test_earliest_finish_is_optimal_for_equal_positive_fees(self):
        generator = random.Random(703)
        for _ in range(500):
            fee = generator.randint(1, 100)
            requests = []
            for _ in range(generator.randint(0, 10)):
                start = generator.randint(0, 20)
                finish = generator.randint(start + 1, start + 8)
                requests.append((start, finish, fee))
            with self.subTest(requests=requests):
                self.assertEqual(
                    greedy_earliest_finish(requests)[0],
                    best_schedule(requests)[0],
                )

    def test_back_to_back_requests_fit(self):
        requests = [(0, 2, 4), (2, 5, 6), (5, 7, 3)]
        self.assertEqual(best_schedule(requests), (13, [0, 1, 2]))
        self.assertEqual(greedy_earliest_finish(requests), (13, [0, 1, 2]))

    def test_brute_force_rejects_more_than_15_requests(self):
        with self.assertRaises(ValueError):
            brute_force([(i, i + 1, 1) for i in range(16)])


if __name__ == "__main__":
    unittest.main()
