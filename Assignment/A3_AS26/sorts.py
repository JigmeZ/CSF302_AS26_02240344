"""In-place integer sorting algorithms for Assignment 3."""

import random


def quicksort_basic(a):
    """Sort *a* in place using Lomuto partitioning and the last-item pivot."""

    def sort(low, high):
        if low >= high:
            return

        pivot = a[high]
        boundary = low - 1
        for index in range(low, high):
            if a[index] <= pivot:
                boundary += 1
                a[boundary], a[index] = a[index], a[boundary]

        pivot_index = boundary + 1
        a[pivot_index], a[high] = a[high], a[pivot_index]
        sort(low, pivot_index - 1)
        sort(pivot_index + 1, high)

    sort(0, len(a) - 1)


def quicksort_improved(a, cutoff=16):
    """Sort *a* in place with randomized three-way quicksort and insertion sort."""

    if not isinstance(cutoff, int) or isinstance(cutoff, bool) or cutoff < 1:
        raise ValueError("cutoff must be a positive integer")

    def insertion_sort(low, high):
        for index in range(low + 1, high + 1):
            value = a[index]
            position = index - 1
            while position >= low and a[position] > value:
                a[position + 1] = a[position]
                position -= 1
            a[position + 1] = value

    def sort(low, high):
        while low < high:
            if high - low + 1 <= cutoff:
                insertion_sort(low, high)
                return

            pivot = a[random.randrange(low, high + 1)]
            less = low
            current = low
            greater = high

            while current <= greater:
                if a[current] < pivot:
                    a[less], a[current] = a[current], a[less]
                    less += 1
                    current += 1
                elif a[current] > pivot:
                    a[current], a[greater] = a[greater], a[current]
                    greater -= 1
                else:
                    current += 1

            left_size = less - low
            right_size = high - greater
            if left_size < right_size:
                if left_size > 1:
                    sort(low, less - 1)
                low = greater + 1
            else:
                if right_size > 1:
                    sort(greater + 1, high)
                high = less - 1

        if low < high:
            insertion_sort(low, high)

    sort(0, len(a) - 1)
