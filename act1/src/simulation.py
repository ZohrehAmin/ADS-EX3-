import os
import random
import matplotlib.pyplot as plt

# Ensure output directories exist
os.makedirs("act1/figures", exist_ok=True)
os.makedirs("act1/results", exist_ok=True)

class ChainingHashTable:
    def __init__(self, m):
        self.m = m
        self.table = [[] for _ in range(m)]

    def _hash(self, key):
        return hash(key) % self.m

    def insert(self, key):
        idx = self._hash(key)
        self.table[idx].append(key)

    def lookup(self, key):
        idx = self._hash(key)
        probes = 0
        for item in self.table[idx]:
            probes += 1
            if item == key:
                return probes
        return probes

    def get_longest_chain(self):
        return max(len(bucket) for bucket in self.table)


class LinearProbingHashTable:
    def __init__(self, m):
        self.m = m
        self.table = [None] * m

    def _hash(self, key):
        return hash(key) % self.m

    def insert(self, key):
        idx = self._hash(key)
        while self.table[idx] is not None:
            idx = (idx + 1) % self.m
        self.table[idx] = key

    def lookup(self, key):
        idx = self._hash(key)
        probes = 0
        while self.table[idx] is not None:
            probes += 1
            if self.table[idx] == key:
                return probes
            idx = (idx + 1) % self.m
        return probes + 1

    def get_longest_cluster(self):
        occupied = [1 if slot is not None else 0 for slot in self.table]
        if sum(occupied) == 0:
            return 0
        if sum(occupied) == self.m:
            return self.m

        # Account for circular wrap-around clusters
        doubled = occupied + occupied
        max_c = 0
        cur_c = 0
        for val in doubled:
            if val == 1:
                cur_c += 1
                max_c = max(max_c, cur_c)
            else:
                cur_c = 0
        return min(max_c, self.m)


def run_experiment_f1(n_list, report_file):
    chain_mean, chain_max = [], []
    linear_mean, linear_max = [], []
    chain_longest_chains = []
    linear_longest_clusters = []

    with open(report_file, "a", encoding="utf-8") as f:
        f.write("## Act 1 - Experiment F1: Scale vs Lookup Cost & Extreme Structures\n\n")
        f.write("Fixed load factor $\\alpha = 0.5$ ($m = 2n$)\n\n")
        f.write("| n | Chaining Mean Probe | Chaining Max Probe | Longest Chain | Linear Mean Probe | Linear Max Probe | Longest Cluster |\n")
        f.write("|---|---|---|---|---|---|---|\n")

        for n in n_list:
            m = 2 * n
            keys = [random.randint(1, 10**9) for _ in range(n)]

            # Chaining experiment
            ht_chain = ChainingHashTable(m)
            for k in keys:
                ht_chain.insert(k)
            c_probes = [ht_chain.lookup(k) for k in keys]
            c_mean = sum(c_probes) / len(c_probes)
            c_max = max(c_probes)
            l_chain = ht_chain.get_longest_chain()

            chain_mean.append(c_mean)
            chain_max.append(c_max)
            chain_longest_chains.append(l_chain)

            # Linear Probing experiment
            ht_linear = LinearProbingHashTable(m)
            for k in keys:
                ht_linear.insert(k)
            l_probes = [ht_linear.lookup(k) for k in keys]
            lin_mean = sum(l_probes) / len(l_probes)
            lin_max = max(l_probes)
            l_cluster = ht_linear.get_longest_cluster()

            linear_mean.append(lin_mean)
            linear_max.append(lin_max)
            linear_longest_clusters.append(l_cluster)

            print(f"[F1] n={n:<7} | Chain: mean={c_mean:.2f}, max={c_max:<2}, longest_chain={l_chain:<2} | Linear: mean={lin_mean:.2f}, max={lin_max:<2}, longest_cluster={l_cluster}")

            f.write(f"| {n} | {c_mean:.4f} | {c_max} | {l_chain} | {lin_mean:.4f} | {lin_max} | {l_cluster} |\n")

        f.write("\n\n")

    # Generate and save F1 plots
    plt.figure(figsize=(10, 5))
    plt.plot(n_list, chain_mean, marker='o', label='Chaining - Mean Probes')
    plt.plot(n_list, chain_max, marker='s', label='Chaining - Max Probes')
    plt.plot(n_list, linear_mean, marker='^', label='Linear Probing - Mean Probes')
    plt.plot(n_list, linear_max, marker='d', label='Linear Probing - Max Probes')
    plt.xscale('log')
    plt.xlabel('n (log scale)')
    plt.ylabel('Probe Cost')
    plt.title('Act 1 (F1): Mean vs Max Lookup Probes (alpha = 0.5)')
    plt.legend()
    plt.grid(True)
    plt.savefig('act1/figures/f1_lookup_cost.png', bbox_inches='tight')
    plt.close()


def run_experiment_f2(alphas, report_file, n=10000):
    linear_means, linear_maxes = [], []
    longest_clusters = []

    with open(report_file, "a", encoding="utf-8") as f:
        f.write("## Act 1 - Experiment F2: Critical Slowdown as $\\alpha \\to 1$\n\n")
        f.write(f"Fixed $n = {n}$\n\n")
        f.write("| Load Factor ($\\alpha$) | Table Size ($m$) | Linear Mean Probe | Linear Max Probe | Longest Cluster |\n")
        f.write("|---|---|---|---|---|\n")

        for alpha in alphas:
            m = int(n / alpha)
            keys = [random.randint(1, 10**9) for _ in range(n)]

            ht = LinearProbingHashTable(m)
            for k in keys:
                ht.insert(k)

            probes = [ht.lookup(k) for k in keys]
            mean_p = sum(probes) / len(probes)
            max_p = max(probes)
            l_cluster = ht.get_longest_cluster()

            linear_means.append(mean_p)
            linear_maxes.append(max_p)
            longest_clusters.append(l_cluster)

            print(f"[F2] alpha={alpha:.2f} | Linear: mean={mean_p:.2f}, max={max_p:<3}, longest_cluster={l_cluster}")

            f.write(f"| {alpha:.2f} | {m} | {mean_p:.4f} | {max_p} | {l_cluster} |\n")

        f.write("\n")

    # Generate and save F2 plot
    plt.figure(figsize=(10, 5))
    plt.plot(alphas, linear_means, marker='o', color='purple', label='Linear Probing - Mean Probes')
    plt.plot(alphas, linear_maxes, marker='x', color='red', label='Linear Probing - Max Probes')
    plt.xlabel('Load Factor (alpha)')
    plt.ylabel('Probe Cost')
    plt.title('Act 1 (F2): Lookup Cost Breakdown Near Capacity')
    plt.legend()
    plt.grid(True)
    plt.savefig('act1/figures/f2_breakdown.png', bbox_inches='tight')
    plt.close()


if __name__ == '__main__':
    random.seed(42)
    report_path = "act1/results/act1_metrics_report.md"

    # Reset or initialize the report file
    with open(report_path, "w", encoding="utf-8") as f:
        f.write("# Act 1: Empirical Instrumentation & Simulation Report\n\n")

    print("Running Experiment F1...")
    # Scale test for Act 1
    test_n = [1000, 5000, 10000, 20000,50000,100000,200000,500000,1000000]
    run_experiment_f1(test_n, report_path)

    print("\nRunning Experiment F2...")
    # Capacity breakdown test
    test_alphas = [0.5, 0.6, 0.7, 0.8, 0.85, 0.9, 0.95, 0.98]
    run_experiment_f2(test_alphas, report_path, n=10000)

    print(f"\nAll metrics successfully saved to: {report_path}")
    print("All figures successfully saved to: act1/figures/")
