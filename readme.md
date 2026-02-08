# Assignment 3: Understanding Algorithm Efficiency and Scalability

## Overview

This repository contains implementations and analysis of two fundamental algorithms:

1. **Randomized Quicksort** — with empirical comparison against Deterministic Quicksort
2. **Hash Table with Chaining** — using universal hashing and dynamic resizing

## Repository Structure

```
├── randomized_quicksort.py   # Part 1: Quicksort implementations + benchmarks
├── hash_table_chaining.py    # Part 2: Hash table implementation + benchmarks
├── report.md                 # Detailed theoretical analysis and discussion
└── README.md                 # This file
└── screenshots               # Working Screenshots

```

## How to Run

**Prerequisites:** Python 3.7+ (standard library only — no external packages needed).

### Part 1 — Randomized Quicksort

```bash
python randomized_quicksort.py
```

This will:

- Run edge-case correctness tests (empty arrays, duplicates, sorted inputs, etc.)
- Benchmark Randomized vs. Deterministic Quicksort across four input distributions and five array sizes
- Save benchmark results to `benchmark_results.csv`
- Print a discussion of results

### Part 2 — Hash Table with Chaining

```bash
python hash_table_chaining.py
```

This will:

- Run correctness tests (insert, search, delete, update, stress test with 10,000 keys)
- Benchmark insert/search/delete times for n up to 100,000
- Demonstrate how search time grows with load factor (fixed-capacity experiment)
- Print an analysis summary

## Summary of Findings

### Randomized Quicksort

- **Average-case complexity:** O(n log n), proven via indicator random variables.
- **Empirical results:** Randomized Quicksort maintains stable O(n log n) performance across all input distributions (random, sorted, reverse-sorted, repeated elements).
- **Deterministic Quicksort** degrades to O(n²) on sorted and reverse-sorted inputs, often exceeding Python's recursion limit for n ≥ 5,000.

### Hash Table with Chaining

- **Expected operation times:** O(1 + α) for search and delete, O(1) amortized for insert, where α = n/m is the load factor.
- **Dynamic resizing** (doubling at α > 0.75, halving at α < 0.10) keeps all operations effectively O(1).
- **Universal hashing** prevents adversarial worst-case behavior.
- **Empirical demonstration** confirms that search time grows linearly with load factor when resizing is disabled.
