"""Scheduling algorithms for Assignment 4: Booking the Hall."""

from bisect import bisect_right


def _schedule_order(chosen, requests):
    """Return request indices in chronological order."""
    return sorted(chosen, key=lambda i: (requests[i][0], requests[i][1], i))


def _greedy(requests, priority):
    chosen = []
    for index in sorted(range(len(requests)), key=lambda i: priority(i, requests[i])):
        start, finish, _ = requests[index]
        if all(
            finish <= requests[other][0] or requests[other][1] <= start
            for other in chosen
        ):
            chosen.append(index)

    chosen = _schedule_order(chosen, requests)
    return sum(requests[index][2] for index in chosen), chosen


def greedy_earliest_finish(requests):
    """Choose compatible requests in earliest-finish order."""
    return _greedy(requests, lambda i, request: (request[1], request[0], i))


def greedy_highest_fee(requests):
    """Choose compatible requests in highest-fee-first order."""
    return _greedy(requests, lambda i, request: (-request[2], request[0], i))


def best_schedule(requests):
    """Return a maximum-fee compatible schedule using weighted interval DP."""
    ordered = sorted(
        range(len(requests)),
        key=lambda i: (requests[i][1], requests[i][0], i),
    )
    finishes = [requests[i][1] for i in ordered]

    # dp[j] is the best fee using the first j requests in finish-time order.
    dp = [0] * (len(ordered) + 1)
    predecessors = [0] * len(ordered)
    for j, index in enumerate(ordered):
        start, _, fee = requests[index]
        predecessors[j] = bisect_right(finishes, start, 0, j)
        dp[j + 1] = max(dp[j], fee + dp[predecessors[j]])

    chosen = []
    j = len(ordered)
    while j:
        index = ordered[j - 1]
        fee = requests[index][2]
        if fee + dp[predecessors[j - 1]] > dp[j - 1]:
            chosen.append(index)
            j = predecessors[j - 1]
        else:
            j -= 1

    chosen = _schedule_order(chosen, requests)
    return dp[-1], chosen


def brute_force(requests):
    """Return the best schedule by checking every subset (at most 15 requests)."""
    if len(requests) > 15:
        raise ValueError("brute_force supports at most 15 requests")

    best_fee = 0
    best_chosen = []
    chosen = []

    def search(index, fee):
        nonlocal best_fee, best_chosen
        if index == len(requests):
            if fee > best_fee:
                best_fee = fee
                best_chosen = chosen.copy()
            return

        search(index + 1, fee)
        start, finish, request_fee = requests[index]
        if all(
            finish <= requests[other][0] or requests[other][1] <= start
            for other in chosen
        ):
            chosen.append(index)
            search(index + 1, fee + request_fee)
            chosen.pop()

    search(0, 0)
    best_chosen = _schedule_order(best_chosen, requests)
    return best_fee, best_chosen
