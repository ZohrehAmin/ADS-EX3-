import random
import os
import matplotlib.pyplot as plt

# --- 1. Chaining Hash Table Implementation ---
class ChainingHashTable:
    def __init__(self, capacity):
        self.capacity = capacity
        self.table = [[] for _ in range(capacity)]
        self.size = 0

    def _hash(self, key):
        return hash(key) % self.capacity

    def insert(self, key):
        idx = self._hash(key)
        # Check if key already exists to avoid duplicates in measurement
        if key not in self.table[idx]:
            self.table[idx].append(key)
            self.size += 1

    def search(self, key):
        """Returns (found, probe_count)"""
        idx = self._hash(key)
        probes = 0
        for item in self.table[idx]:
            probes += 1
            if item == key:
                return True, probes
        return False, probes

    def max_chain_length(self):
        if not self.table:
            return 0
        return max(len(chain) for chain in self.table)


# --- 2. Linear Probing Hash Table Implementation ---
class LinearProbingHashTable:
    def __init__(self, capacity):
        self.capacity = capacity
        self.table = [None] * capacity
        self.size = 0

    def _hash(self, key):
        return hash(key) % self.capacity

    def insert(self, key):
        if self.size >= self.capacity:
            raise Exception("Table is full")
        idx = self._hash(key)
        original_idx = idx
        while self.table[idx] is not None:
            if self.table[idx] == key:
                return
            idx = (idx + 1) % self.capacity
            if idx == original_idx:
                raise Exception("Table is full")
        self.table[idx] = key
        self.size += 1

    def search(self, key):
        """Returns (found, probe_count)"""
        idx = self._hash(key)
        original_idx = idx
        probes = 0
        while self.table[idx] is not None:
            probes += 1
            if self.table[idx] == key:
                return True, probes
            idx = (idx + 1) % self.capacity
            if idx == original_idx:
                break
        return False, probes

    def max_cluster_size(self):
        """Calculates the maximum contiguous cluster of occupied slots."""
        if self.size == 0:
            return 0
        max_len = 0
        current_len = 0
        n = self.capacity
        # Double the array conceptually to handle circular clusters
        extended = self.table + self.table
        for item in extended:
            if item is not None:
                current_len += 1
                if current_len > max_len:
                    max_len = current_len
            else:
                current_len = 0
        return min(max_len, n)


# --- Experiment F1: Scaling (n from 10^3 to 10^5 for performance/time balance) ---
def run_f1_experiment():
    print("Running Experiment F1 (Scaling & Worst-Case vs Expected Probes)...")
    random.seed(42)
    
    ns = [1000, 5000, 10000, 25000, 50000, 100000]
    
    chain_avg_probes = []
    chain_max_probes = []
    lp_avg_probes = []
    lp_max_probes = []

    for n in ns:
        # Chaining with m = n (alpha = 1.0)
        m_chain = n
        ht_chain = ChainingHashTable(m_chain)
        
        # Linear Probing with m = 2n (alpha = 0.5)
        m_lp = 2 * n
        ht_lp = LinearProbingHashTable(m_lp)

        keys = [random.randint(1, 10**9) for _ in range(n)]
        
        for k in keys:
            ht_chain.insert(k)
            ht_lp.insert(k)

        # Measure searches on a sample of keys
        sample_keys = random.sample(keys, min(500, n))
        
        # Chaining metrics
        c_probes = []
        for k in sample_keys:
            _, p = ht_chain.search(k)
            c_probes.append(p)
        chain_avg_probes.append(sum(c_probes) / len(c_probes))
        chain_max_probes.append(ht_chain.max_chain_length())

        # Linear Probing metrics
        lp_probes = []
        for k in sample_keys:
            _, p = ht_lp.search(k)
            lp_probes.append(p)
        lp_avg_probes.append(sum(lp_probes) / len(lp_probes))
        lp_max_probes.append(ht_lp.max_cluster_size())

    os.makedirs("act1/figures", exist_ok=True)

    # Plot F1 Results
    plt.figure(figsize=(10, 6))
    plt.plot(ns, chain_avg_probes, 'o-', label='Chaining Avg Probes (α=1.0)')
    plt.plot(ns, chain_max_probes, 's--', label='Chaining Max Chain (Worst-Case)')
    plt.plot(ns, lp_avg_probes, '^-', label='Linear Probing Avg Probes (α=0.5)')
    plt.plot(ns, lp_max_probes, 'd--', label='Linear Probing Max Cluster (Worst-Case)')
    
    plt.xlabel('Number of Elements (n)')
    plt.ylabel('Cost / Probes')
    plt.title('Act I - F1: Expected vs Worst-Case Search Cost Scaling')
    plt.legend()
    plt.grid(True)
    plt.savefig('act1/figures/f1_scaling.png', dpi=300)
    plt.close()
    print("F1 completed. Plot saved to act1/figures/f1_scaling.png")


# --- Experiment F2: Load Factor Cliff (Fixed M = 50,000, alpha from 0.50 to 0.99) ---
def run_f2_experiment():
    print("Running Experiment F2 (Linear Probing Load Factor Cliff)...")
    random.seed(42)

    M = 50000
    # Test alpha values from 0.50 to 0.99
    alphas = [0.50, 0.60, 0.70, 0.75, 0.80, 0.85, 0.90, 0.93, 0.95, 0.97, 0.99]
    
    avg_probes_list = []
    max_cluster_list = []

    for alpha in alphas:
        n = int(M * alpha)
        ht = LinearProbingHashTable(M)
        keys = []
        while len(keys) < n:
            k = random.randint(1, 10**9)
            if k not in keys:
                keys.append(k)

        for k in keys:
            ht.insert(k)

        sample_keys = random.sample(keys, min(1000, n))
        probes = []
        for k in sample_keys:
            _, p = ht.search(k)
            probes.append(p)

        avg_probes_list.append(sum(probes) / len(probes))
        max_cluster_list.append(ht.max_cluster_size())

    # Plot F2 Results
    plt.figure(figsize=(10, 6))
    plt.plot(alphas, avg_probes_list, 'o-r', label='Average Probes')
    plt.axvline(x=0.90, color='gray', linestyle=':', label='Observed Cliff / Knee (~0.90)')
    
    plt.xlabel('Load Factor (α = n / M)')
    plt.ylabel('Average Search Probes')
    plt.title('Act I - F2: Linear Probing Load Factor Cliff')
    plt.legend()
    plt.grid(True)
    plt.savefig('act1/figures/f2_cliff.png', dpi=300)
    plt.close()
    print("F2 completed. Plot saved to act1/figures/f2_cliff.png")


if __name__ == "__main__":
    run_f1_experiment()
    run_f2_experiment()
