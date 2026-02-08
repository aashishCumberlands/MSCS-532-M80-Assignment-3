# Assignment 3: Understanding Algorithm Efficiency and Scalability — Report

## Part 1: Randomized Quicksort

### 1.1 Implementation Overview

The Randomized Quicksort implementation uses the **Lomuto partition scheme** with a uniformly random pivot selection. Before partitioning a subarray `arr[low..high]`, a random index `rand_idx` is chosen from `[low, high]`, and the element at that index is swapped to the end of the subarray so that the standard Lomuto partition can proceed unchanged.

Edge cases handled:

- **Empty arrays**: The base case `low < high` immediately returns.
- **Single-element arrays**: Same base case applies.
- **Already sorted / reverse-sorted arrays**: Random pivot selection avoids the worst-case O(n²) behavior that plagues deterministic first-element pivot selection.
- **Arrays with repeated elements**: The `<=` comparison in the partition ensures correctness; elements equal to the pivot land on the left side.

### 1.2 Average-Case Time Complexity Analysis

**Claim:** The expected running time of Randomized Quicksort on an array of n elements is **O(n log n)**.

#### Proof using Indicator Random Variables

Let the input array have elements z₁ < z₂ < … < zₙ (the sorted order). Define the indicator random variable:

$$X_{ij} = \begin{cases} 1 & \text{if } z_i \text{ and } z_j \text{ are compared during execution} \\ 0 & \text{otherwise} \end{cases}$$

The total number of comparisons is:

$$T(n) = \sum_{i=1}^{n-1} \sum_{j=i+1}^{n} X_{ij}$$

Taking expectations:

$$E[T(n)] = \sum_{i=1}^{n-1} \sum_{j=i+1}^{n} \Pr[z_i \text{ is compared with } z_j]$$

**Key insight:** Elements zᵢ and zⱼ are compared if and only if one of them is the **first element from the set {zᵢ, zᵢ₊₁, …, zⱼ}** to be chosen as a pivot. If any element strictly between zᵢ and zⱼ is chosen as pivot first, then zᵢ and zⱼ are separated into different sub-problems and never compared.

Since the pivot is chosen uniformly at random, each of the (j − i + 1) elements in {zᵢ, …, zⱼ} is equally likely to be the first one chosen as a pivot. The probability that zᵢ or zⱼ is selected first is:

$$\Pr[X_{ij} = 1] = \frac{2}{j - i + 1}$$

Therefore:

$$E[T(n)] = \sum_{i=1}^{n-1} \sum_{j=i+1}^{n} \frac{2}{j - i + 1}$$

Substituting k = j − i:

$$E[T(n)] = \sum_{i=1}^{n-1} \sum_{k=1}^{n-i} \frac{2}{k + 1} \le \sum_{i=1}^{n-1} \sum_{k=1}^{n} \frac{2}{k} = \sum_{i=1}^{n-1} 2H_n$$

where Hₙ = 1 + 1/2 + 1/3 + … + 1/n = Θ(ln n) is the n-th harmonic number. Thus:

$$E[T(n)] \le 2(n - 1) H_n = 2(n - 1) \cdot \Theta(\ln n) = \Theta(n \log n)$$

#### Alternative View: Recurrence Relation

If we assume the pivot splits the array at rank k (1-indexed) with equal probability 1/n for each k, the recurrence for expected comparisons is:

$$E[T(n)] = (n - 1) + \frac{1}{n} \sum_{k=0}^{n-1} \left[ E[T(k)] + E[T(n - 1 - k)] \right]$$

By symmetry:

$$E[T(n)] = (n - 1) + \frac{2}{n} \sum_{k=0}^{n-1} E[T(k)]$$

Solving this recurrence (e.g., via the substitution E[T(n)] ≤ cn ln n) yields E[T(n)] = O(n log n).

### 1.3 Empirical Comparison

The benchmarking script (`randomized_quicksort.py`) compares Randomized Quicksort against Deterministic Quicksort (first-element pivot) on four distributions at sizes n ∈ {100, 500, 1000, 5000, 10000}.

#### Observed Results (Summary)

| Distribution   | Randomized QS | Deterministic QS | Notes                                                                                                 |
| -------------- | ------------- | ---------------- | ----------------------------------------------------------------------------------------------------- |
| Random         | O(n log n)    | O(n log n)       | Similar performance — first element is a "random" pivot when input is random.                         |
| Sorted         | O(n log n)    | O(n²) / RecErr   | Deterministic picks the minimum every time → maximally unbalanced partitions.                         |
| Reverse Sorted | O(n log n)    | O(n²) / RecErr   | Same pathology — picks the maximum every time.                                                        |
| Repeated       | O(n log n)    | O(n log n)\*     | Both cope, but deterministic may be slightly slower due to unbalanced splits on low-cardinality data. |

\* Deterministic Quicksort on sorted/reverse-sorted inputs of size 10,000 often exceeds Python's default recursion limit, confirming the O(n) recursion depth (and hence O(n²) time).

#### Discussion of Discrepancies

- **Constant factors:** Python's interpreted overhead means absolute times are larger than C/C++ implementations, but the _relative_ growth rates match theory.
- **Recursion limit:** Python's default limit of 1,000 frames makes the O(n) recursion depth of worst-case deterministic Quicksort a practical failure mode, not just a theoretical one.
- **Randomized QS stability:** Across all distributions, Randomized Quicksort's running time scales consistently with n log n, confirming that random pivot selection eliminates input-dependent worst cases.

---

## Part 2: Hashing with Chaining

### 2.1 Implementation Overview

The hash table uses **chaining** (each bucket is a Python list of `(key, value)` tuples) and a **universal hash function**:

$$h(k) = ((a \cdot \text{hash}(k) + b) \bmod p) \bmod m$$

where p is a large prime (109345121), and a, b are chosen randomly at initialization (a ∈ {1, …, p−1}, b ∈ {0, …, p−1}). New random coefficients are selected on every resize to maintain universality.

**Dynamic resizing:**

- The table **doubles** when the load factor α = n/m exceeds 0.75.
- The table **halves** (down to a minimum of 8 slots) when α drops below 0.10.

This keeps α bounded and ensures O(1) expected-time operations.

### 2.2 Theoretical Analysis

Under the **Simple Uniform Hashing Assumption (SUHA)** — each key is equally likely to hash to any of the m slots, independently of other keys — the expected chain length in each slot is α = n/m.

| Operation                 | Expected Time  | Explanation                                                                                                                                 |
| ------------------------- | -------------- | ------------------------------------------------------------------------------------------------------------------------------------------- |
| **Insert**                | O(1) amortized | Hash the key O(1), append to chain O(1). Amortized because occasional resizes cost O(n) but happen infrequently (doubling argument).        |
| **Search (successful)**   | Θ(1 + α)       | Compute hash O(1), then traverse an expected α/2 nodes on average (element is equally likely to be anywhere in the chain), giving Θ(1 + α). |
| **Search (unsuccessful)** | Θ(1 + α)       | Must traverse the entire chain of expected length α.                                                                                        |
| **Delete**                | Θ(1 + α)       | Same as successful search (find the node) plus O(1) removal.                                                                                |

### 2.3 Load Factor and Performance

The **load factor** α = n/m is the single most important parameter governing hash table performance:

- **α < 1:** On average, each chain has fewer than one element. Operations are effectively O(1).
- **α ≈ 1:** Chains average one element. Still fast, but collisions are common.
- **α >> 1:** Chains grow long. Search degrades toward O(n) in the worst case.

The benchmark `demonstrate_load_factor_effect()` in the code fixes the table capacity at 1000 and inserts increasing numbers of elements, showing that average search time grows linearly with α — directly confirming the O(1 + α) theoretical bound.

### 2.4 Strategies for Maintaining Low Load Factor

1. **Dynamic resizing (implemented):** Double the table size when α exceeds a threshold (0.75 in our implementation). This is the most common approach and yields O(1) amortized insertion cost via the standard doubling argument.

2. **Shrinking on deletion:** Halve the table when α drops below a lower threshold (0.10), avoiding wasted memory after many deletions.

3. **Universal hashing (implemented):** Choosing hash function coefficients randomly from a universal family guarantees that for any fixed set of keys, the expected maximum chain length is O(log n / log log n) with high probability, preventing adversarial worst cases.

4. **Good initial capacity estimate:** If the number of elements is known in advance, pre-allocating a table of size ~n/0.5 avoids costly resizes entirely.

---

## Conclusion

Randomized Quicksort's O(n log n) expected time — independent of input distribution — makes it strictly more robust than deterministic first-element Quicksort, whose O(n²) worst case is easily triggered by sorted or nearly-sorted data. The empirical benchmarks confirm this starkly.

Hash tables with chaining offer O(1) expected-time operations when the load factor is kept bounded via dynamic resizing. Universal hashing provides a provable guarantee against adversarial inputs. Together, these techniques make chained hashing one of the most practical data structures for dictionary operations.
