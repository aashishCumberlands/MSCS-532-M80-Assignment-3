"""
Assignment 3 - Part 1: Randomized Quicksort Analysis
=====================================================
Implements Randomized Quicksort (random pivot) and Deterministic Quicksort
(first-element pivot), then empirically compares their performance across
different input distributions and sizes.
"""

import random
import time
import sys
import csv
import os

# Increase recursion limit for large sorted/reverse-sorted inputs
sys.setrecursionlimit(50000)


# ---------------------------------------------------------------------------
# 1. Algorithm Implementations
# ---------------------------------------------------------------------------

def randomized_quicksort(arr):
    """Sort *arr* in-place using Quicksort with a uniformly random pivot."""
    _randomized_qs(arr, 0, len(arr) - 1)


def _randomized_qs(arr, low, high):
    if low < high:
        pivot_index = _randomized_partition(arr, low, high)
        _randomized_qs(arr, low, pivot_index - 1)
        _randomized_qs(arr, pivot_index + 1, high)


def _randomized_partition(arr, low, high):
    """Choose a random pivot, swap it to the end, then partition."""
    rand_idx = random.randint(low, high)
    arr[rand_idx], arr[high] = arr[high], arr[rand_idx]
    return _partition(arr, low, high)


def deterministic_quicksort(arr):
    """Sort *arr* in-place using Quicksort with the first element as pivot."""
    _deterministic_qs(arr, 0, len(arr) - 1)


def _deterministic_qs(arr, low, high):
    if low < high:
        # Move first element to the end so we can reuse the same partition
        arr[low], arr[high] = arr[high], arr[low]
        pivot_index = _partition(arr, low, high)
        _deterministic_qs(arr, low, pivot_index - 1)
        _deterministic_qs(arr, pivot_index + 1, high)


def _partition(arr, low, high):
    """Lomuto partition scheme – pivot is arr[high]."""
    pivot = arr[high]
    i = low - 1
    for j in range(low, high):
        if arr[j] <= pivot:
            i += 1
            arr[i], arr[j] = arr[j], arr[i]
    arr[i + 1], arr[high] = arr[high], arr[i + 1]
    return i + 1


# ---------------------------------------------------------------------------
# 2. Input Generators
# ---------------------------------------------------------------------------

def generate_random_array(n):
    return [random.randint(0, n * 10) for _ in range(n)]


def generate_sorted_array(n):
    return list(range(n))


def generate_reverse_sorted_array(n):
    return list(range(n - 1, -1, -1))


def generate_repeated_elements_array(n):
    """Array where values are drawn from a small set (many duplicates)."""
    return [random.randint(0, max(1, n // 10)) for _ in range(n)]


INPUT_GENERATORS = {
    "random":         generate_random_array,
    "sorted":         generate_sorted_array,
    "reverse_sorted": generate_reverse_sorted_array,
    "repeated":       generate_repeated_elements_array,
}


# ---------------------------------------------------------------------------
# 3. Benchmarking Utilities
# ---------------------------------------------------------------------------

def time_sort(sort_fn, arr, trials=3):
    """Return the *average* wall-clock time (seconds) over `trials` runs."""
    total = 0.0
    for _ in range(trials):
        copy = arr.copy()
        start = time.perf_counter()
        sort_fn(copy)
        end = time.perf_counter()
        total += end - start
    return total / trials


# ---------------------------------------------------------------------------
# 4. Edge-Case Tests
# ---------------------------------------------------------------------------

def run_edge_case_tests():
    """Verify correctness on tricky inputs."""
    print("=" * 60)
    print("EDGE-CASE CORRECTNESS TESTS")
    print("=" * 60)

    test_cases = [
        ("Empty array", []),
        ("Single element", [42]),
        ("Two elements sorted", [1, 2]),
        ("Two elements unsorted", [2, 1]),
        ("All identical", [7, 7, 7, 7, 7]),
        ("Already sorted", list(range(10))),
        ("Reverse sorted", list(range(9, -1, -1))),
        ("Random with duplicates", [3, 1, 4, 1, 5, 9, 2, 6, 5, 3]),
        ("Negative numbers", [-5, -1, -3, 0, 2, -4]),
        ("Large range", [10**6, -10**6, 0, 999999, -999999]),
    ]

    all_passed = True
    for name, arr in test_cases:
        expected = sorted(arr)

        copy1 = arr.copy()
        randomized_quicksort(copy1)

        copy2 = arr.copy()
        deterministic_quicksort(copy2)

        ok = copy1 == expected and copy2 == expected
        status = "PASS" if ok else "FAIL"
        if not ok:
            all_passed = False
        print(f"  [{status}] {name}: {arr[:20]}{'...' if len(arr) > 20 else ''}")

    print()
    return all_passed


# ---------------------------------------------------------------------------
# 5. Empirical Comparison
# ---------------------------------------------------------------------------

def run_benchmarks(sizes=None, trials=3):
    """
    Compare Randomized vs Deterministic Quicksort across input distributions.
    Returns a list of result dicts and prints a summary table.
    """
    if sizes is None:
        sizes = [100, 500, 1000, 5000, 10000]

    results = []

    print("=" * 60)
    print("EMPIRICAL COMPARISON: Randomized vs Deterministic Quicksort")
    print("=" * 60)
    print(f"{'Distribution':<18} {'n':>7} {'Randomized (s)':>16} {'Deterministic (s)':>18} {'Speedup':>9}")
    print("-" * 72)

    for dist_name, gen_fn in INPUT_GENERATORS.items():
        for n in sizes:
            arr = gen_fn(n)

            t_rand = time_sort(randomized_quicksort, arr, trials)

            # For sorted / reverse-sorted, deterministic quicksort hits O(n^2)
            # and may exceed recursion limit on large n – catch gracefully.
            try:
                t_det = time_sort(deterministic_quicksort, arr, trials)
            except RecursionError:
                t_det = float("inf")

            speedup = t_det / t_rand if t_rand > 0 else float("inf")

            det_str = f"{t_det:.6f}" if t_det != float("inf") else "RecursionErr"
            speedup_str = f"{speedup:.2f}x" if t_det != float("inf") else "N/A"

            print(f"  {dist_name:<16} {n:>7} {t_rand:>16.6f} {det_str:>18} {speedup_str:>9}")

            results.append({
                "distribution": dist_name,
                "n": n,
                "randomized_time": t_rand,
                "deterministic_time": t_det,
                "speedup": speedup,
            })

    print()
    return results


def save_results_csv(results, filepath="benchmark_results.csv"):
    """Persist benchmark data for the report."""
    with open(filepath, "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=results[0].keys())
        writer.writeheader()
        writer.writerows(results)
    print(f"Results saved to {filepath}\n")


# ---------------------------------------------------------------------------
# 6. Main
# ---------------------------------------------------------------------------

def main():
    run_edge_case_tests()
    results = run_benchmarks(sizes=[100, 500, 1000, 5000, 10000], trials=3)
    save_results_csv(results)

    # ---- Summary discussion (printed) ----
    print("=" * 60)
    print("DISCUSSION OF RESULTS")
    print("=" * 60)
    print("""
1. Random arrays: Both algorithms perform similarly at ~O(n log n) because
   the first element is already effectively random.

2. Sorted / Reverse-sorted arrays: Deterministic Quicksort degrades to
   O(n^2) because the first element is always the min (or max), producing
   maximally unbalanced partitions.  Randomized Quicksort maintains
   O(n log n) expected time regardless of input order.

3. Arrays with many repeated elements: Both algorithms handle duplicates,
   but Deterministic Quicksort can still suffer from poor pivot choices.
   Randomized Quicksort is more robust on average.

4. Empirical vs Theoretical:
   - On random data, timings for both algorithms grow proportionally to
     n log n, consistent with average-case analysis.
   - On sorted data, the quadratic blowup of Deterministic Quicksort is
     clearly visible (and may even hit Python's recursion limit for large n).
   - Randomized Quicksort's times remain stable across all distributions,
     confirming its O(n log n) expected-case guarantee.
""")


if __name__ == "__main__":
    main()