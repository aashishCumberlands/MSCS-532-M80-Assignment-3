"""
Assignment 3 - Part 2: Hashing with Chaining
==============================================
Implements a hash table that uses chaining (linked lists) for collision
resolution, a universal-style hash function, and dynamic resizing to keep
the load factor bounded.
"""

import random
import time


# ---------------------------------------------------------------------------
# 1. Hash Table Implementation
# ---------------------------------------------------------------------------

class HashTableChaining:
    """
    Hash table with chaining for collision resolution.

    Features
    --------
    * Universal hash function family:  h(k) = ((a*k + b) mod p) mod m
      where p is a large prime, a ∈ {1,…,p-1}, b ∈ {0,…,p-1}.
    * Dynamic resizing: the table doubles when load factor > MAX_LOAD and
      halves when load factor < MIN_LOAD (with a minimum table size).
    """

    _PRIME = 109345121          # large prime for universal hashing
    _INITIAL_CAPACITY = 8
    _MAX_LOAD = 0.75            # trigger grow
    _MIN_LOAD = 0.1             # trigger shrink (if capacity > initial)
    _MIN_CAPACITY = 8

    def __init__(self, capacity=None):
        self._capacity = capacity or self._INITIAL_CAPACITY
        self._size = 0
        self._buckets = [[] for _ in range(self._capacity)]
        # Random coefficients for universal hashing
        self._a = random.randint(1, self._PRIME - 1)
        self._b = random.randint(0, self._PRIME - 1)

    # ---- Hash function --------------------------------------------------

    def _hash(self, key):
        """Universal hash: h(k) = ((a * hash(k) + b) mod p) mod m."""
        return ((self._a * hash(key) + self._b) % self._PRIME) % self._capacity

    # ---- Core operations ------------------------------------------------

    def insert(self, key, value):
        """
        Insert or update a key-value pair.
        Amortized O(1) expected time under simple uniform hashing.
        """
        idx = self._hash(key)
        bucket = self._buckets[idx]

        # Update existing key
        for i, (k, v) in enumerate(bucket):
            if k == key:
                bucket[i] = (key, value)
                return

        # New key
        bucket.append((key, value))
        self._size += 1

        # Resize if load factor exceeded
        if self._size / self._capacity > self._MAX_LOAD:
            self._resize(self._capacity * 2)

    def search(self, key):
        """
        Return the value associated with *key*, or raise KeyError.
        O(1 + α) expected time, where α = n/m is the load factor.
        """
        idx = self._hash(key)
        for k, v in self._buckets[idx]:
            if k == key:
                return v
        raise KeyError(f"Key not found: {key}")

    def delete(self, key):
        """
        Remove the key-value pair for *key*, or raise KeyError.
        O(1 + α) expected time.
        """
        idx = self._hash(key)
        bucket = self._buckets[idx]
        for i, (k, v) in enumerate(bucket):
            if k == key:
                bucket.pop(i)
                self._size -= 1
                # Shrink if load factor too low
                if (self._capacity > self._MIN_CAPACITY and
                        self._size / self._capacity < self._MIN_LOAD):
                    self._resize(max(self._MIN_CAPACITY, self._capacity // 2))
                return v
        raise KeyError(f"Key not found: {key}")

    # ---- Dynamic resizing -----------------------------------------------

    def _resize(self, new_capacity):
        """Rehash all entries into a new table of size *new_capacity*."""
        old_buckets = self._buckets
        self._capacity = new_capacity
        self._buckets = [[] for _ in range(self._capacity)]
        # Pick fresh random coefficients to maintain universality
        self._a = random.randint(1, self._PRIME - 1)
        self._b = random.randint(0, self._PRIME - 1)
        self._size = 0
        for bucket in old_buckets:
            for key, value in bucket:
                self.insert(key, value)

    # ---- Utility --------------------------------------------------------

    def __len__(self):
        return self._size

    def __contains__(self, key):
        try:
            self.search(key)
            return True
        except KeyError:
            return False

    def load_factor(self):
        return self._size / self._capacity

    def stats(self):
        """Return a dict with diagnostic information."""
        chain_lengths = [len(b) for b in self._buckets]
        return {
            "size": self._size,
            "capacity": self._capacity,
            "load_factor": self.load_factor(),
            "max_chain": max(chain_lengths) if chain_lengths else 0,
            "avg_chain": sum(chain_lengths) / len(chain_lengths) if chain_lengths else 0,
            "empty_slots": chain_lengths.count(0),
        }

    def __repr__(self):
        s = self.stats()
        return (f"HashTableChaining(size={s['size']}, capacity={s['capacity']}, "
                f"load_factor={s['load_factor']:.3f}, max_chain={s['max_chain']})")


# ---------------------------------------------------------------------------
# 2. Correctness Tests
# ---------------------------------------------------------------------------

def run_correctness_tests():
    print("=" * 60)
    print("HASH TABLE CORRECTNESS TESTS")
    print("=" * 60)

    ht = HashTableChaining()
    all_passed = True

    def check(condition, label):
        nonlocal all_passed
        status = "PASS" if condition else "FAIL"
        if not condition:
            all_passed = False
        print(f"  [{status}] {label}")

    # Insert & Search
    ht.insert("apple", 1)
    ht.insert("banana", 2)
    ht.insert("cherry", 3)
    check(ht.search("apple") == 1, "Insert/Search 'apple'")
    check(ht.search("banana") == 2, "Insert/Search 'banana'")
    check(ht.search("cherry") == 3, "Insert/Search 'cherry'")
    check(len(ht) == 3, f"Size after 3 inserts = {len(ht)}")

    # Update existing key
    ht.insert("apple", 100)
    check(ht.search("apple") == 100, "Update existing key 'apple'")
    check(len(ht) == 3, f"Size unchanged after update = {len(ht)}")

    # Delete
    ht.delete("banana")
    check(len(ht) == 2, f"Size after delete = {len(ht)}")
    try:
        ht.search("banana")
        check(False, "Search deleted key should raise KeyError")
    except KeyError:
        check(True, "Search deleted key raises KeyError")

    # Delete non-existent key
    try:
        ht.delete("nonexistent")
        check(False, "Delete non-existent key should raise KeyError")
    except KeyError:
        check(True, "Delete non-existent key raises KeyError")

    # __contains__
    check("apple" in ht, "'apple' in ht")
    check("banana" not in ht, "'banana' not in ht")

    # Stress / resize test
    ht2 = HashTableChaining()
    n = 10000
    for i in range(n):
        ht2.insert(i, i * 2)
    check(len(ht2) == n, f"Stress insert: size = {len(ht2)}")
    check(ht2.search(9999) == 19998, "Stress search last key")
    check(ht2.load_factor() <= HashTableChaining._MAX_LOAD + 0.01,
          f"Load factor {ht2.load_factor():.3f} <= {HashTableChaining._MAX_LOAD}")

    # Stress delete
    for i in range(0, n, 2):
        ht2.delete(i)
    check(len(ht2) == n // 2, f"After deleting even keys: size = {len(ht2)}")

    # Integer keys
    ht3 = HashTableChaining()
    for i in range(100):
        ht3.insert(i, i ** 2)
    check(ht3.search(50) == 2500, "Integer key search")

    print()
    return all_passed


# ---------------------------------------------------------------------------
# 3. Performance Benchmarks
# ---------------------------------------------------------------------------

def benchmark_operations(sizes=None, trials=3):
    """Measure average insert, search, and delete times for various n."""
    if sizes is None:
        sizes = [1000, 5000, 10000, 50000, 100000]

    print("=" * 60)
    print("HASH TABLE PERFORMANCE BENCHMARKS")
    print("=" * 60)
    print(f"{'n':>10} {'Insert (s)':>14} {'Search (s)':>14} {'Delete (s)':>14} {'Load Factor':>14}")
    print("-" * 70)

    for n in sizes:
        keys = list(range(n))

        # --- Insert ---
        t_insert = 0.0
        for _ in range(trials):
            ht = HashTableChaining()
            random.shuffle(keys)
            start = time.perf_counter()
            for k in keys:
                ht.insert(k, k)
            t_insert += time.perf_counter() - start
        t_insert /= trials

        # Prepare a filled table for search / delete benchmarks
        ht = HashTableChaining()
        for k in keys:
            ht.insert(k, k)
        lf = ht.load_factor()

        # --- Search (all keys, random order) ---
        t_search = 0.0
        for _ in range(trials):
            random.shuffle(keys)
            start = time.perf_counter()
            for k in keys:
                ht.search(k)
            t_search += time.perf_counter() - start
        t_search /= trials

        # --- Delete (all keys) ---
        t_delete = 0.0
        for _ in range(trials):
            ht_tmp = HashTableChaining()
            for k in keys:
                ht_tmp.insert(k, k)
            random.shuffle(keys)
            start = time.perf_counter()
            for k in keys:
                ht_tmp.delete(k)
            t_delete += time.perf_counter() - start
        t_delete /= trials

        print(f"  {n:>8} {t_insert:>14.6f} {t_search:>14.6f} {t_delete:>14.6f} {lf:>14.3f}")

    print()


def demonstrate_load_factor_effect():
    """Show how performance changes as the load factor increases."""
    print("=" * 60)
    print("LOAD FACTOR vs. SEARCH TIME (dynamic resizing disabled)")
    print("=" * 60)

    fixed_capacity = 1000
    print(f"Fixed table capacity: {fixed_capacity}")
    print(f"{'Elements':>10} {'Load Factor':>14} {'Avg Search (μs)':>18}")
    print("-" * 46)

    for n in [100, 250, 500, 1000, 2000, 5000, 10000]:
        ht = HashTableChaining(capacity=fixed_capacity)
        # Disable auto-resize by setting a huge threshold
        ht._MAX_LOAD = float("inf")

        keys = random.sample(range(n * 10), n)
        for k in keys:
            ht.insert(k, k)

        # Time search
        random.shuffle(keys)
        start = time.perf_counter()
        for k in keys:
            ht.search(k)
        elapsed = time.perf_counter() - start
        avg_us = (elapsed / n) * 1e6

        print(f"  {n:>8} {ht.load_factor():>14.3f} {avg_us:>18.3f}")

    print()
    print("As load factor grows, average search time increases linearly,")
    print("confirming the O(1 + α) expected complexity.\n")


# ---------------------------------------------------------------------------
# 4. Main
# ---------------------------------------------------------------------------

def main():
    run_correctness_tests()
    benchmark_operations(sizes=[1000, 5000, 10000, 50000, 100000])
    demonstrate_load_factor_effect()

    print("=" * 60)
    print("ANALYSIS SUMMARY")
    print("=" * 60)
    print("""
Under simple uniform hashing with load factor α = n/m:
  - Expected search time  (successful):   Θ(1 + α)
  - Expected search time  (unsuccessful): Θ(1 + α)
  - Expected insert time:                 O(1) amortized (with dynamic resizing)
  - Expected delete time:                 Θ(1 + α)

By keeping α ≤ 0.75 via dynamic resizing (doubling the table when needed),
all operations remain O(1) expected time.  The universal hash function
family guarantees that no adversarial key set can systematically degrade
performance.
""")


if __name__ == "__main__":
    main()