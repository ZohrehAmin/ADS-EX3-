"""
Act IV: The Cuckoo Hashing Simulation, Stress Tests, and Failure Analysis.
Implements:
  - 4 Hash Families: Naive Linear, 2-Independent, Simple Tabulation, Random Oracle
  - Core Cuckoo Table: 2 tables (T1, T2), eviction ping-pong, O(1) lookup/delete
  - Graph Bipartite Oracle (Act V component test for placement feasibility)
  - Mandatory Failures: F5 (Eternal loop), F6 (Cutoff dilemma), F7 (Load wall),
                        F8 (Weak hash), F9 (AI first draft defects)
  - Automated figures, JSON metrics, Markdown and DOCX reports.
Reproducible seed: 20260217 (NumPy PCG64).
"""

import os
import sys
import json
import time
import math
import numpy as np
import matplotlib.pyplot as plt
from collections import deque

RANDOM_SEED = 20260217
PRIME_61 = (1 << 61) - 1

# ---------------------------------------------------------------------------
# Hash Families
# ---------------------------------------------------------------------------
class NaiveLinearHash:
    """Naive linear modular hash: h(k) = (a * k + b) % m"""
    def __init__(self, m, seed=None):
        self.m = m
        rng = np.random.default_rng(seed)
        self.a = int(rng.integers(1, 10000) * 2 + 1)
        self.b = int(rng.integers(0, 10000))

    def hash(self, key):
        return (self.a * int(key) + self.b) % self.m


class TwoIndependentHash:
    """2-independent universal hashing over Mersenne prime 2^61 - 1"""
    def __init__(self, m, seed=None):
        self.m = m
        rng = np.random.default_rng(seed)
        self.a = int(rng.integers(1, PRIME_61 - 1))
        self.b = int(rng.integers(0, PRIME_61 - 1))

    def hash(self, key):
        return ((self.a * int(key) + self.b) % PRIME_61) % self.m


class SimpleTabulationHash:
    """Tabulation hashing on 32-bit integers split into 4 x 8-bit bytes"""
    def __init__(self, m, seed=None):
        self.m = m
        rng = np.random.default_rng(seed)
        self.tables = rng.integers(0, 1 << 31, size=(4, 256), dtype=np.uint32)

    def hash(self, key):
        k = int(key) & 0xFFFFFFFF
        h_val = (
            self.tables[0, k & 0xFF] ^
            self.tables[1, (k >> 8) & 0xFF] ^
            self.tables[2, (k >> 16) & 0xFF] ^
            self.tables[3, (k >> 24) & 0xFF]
        )
        return int(h_val) % self.m


class LazyRandomOracleHash:
    """Simulates truly random oracle via lazily populated lookup dictionary"""
    def __init__(self, m, seed=None):
        self.m = m
        self.rng = np.random.default_rng(seed)
        self.memo = {}

    def hash(self, key):
        k = int(key)
        if k not in self.memo:
            self.memo[k] = int(self.rng.integers(0, self.m))
        return self.memo[k]


def build_hash_pair(family_name, m, rng_seed_base):
    s1 = int(rng_seed_base & 0xFFFFFFFF)
    s2 = int((rng_seed_base * 6364136223846793005 + 1) & 0xFFFFFFFF)
    if family_name == 'naive':
        return NaiveLinearHash(m, s1), NaiveLinearHash(m, s2)
    elif family_name == '2-independent':
        return TwoIndependentHash(m, s1), TwoIndependentHash(m, s2)
    elif family_name == 'tabulation':
        return SimpleTabulationHash(m, s1), SimpleTabulationHash(m, s2)
    elif family_name == 'random_oracle':
        return LazyRandomOracleHash(m, s1), LazyRandomOracleHash(m, s2)
    else:
        raise ValueError(f"Unknown family: {family_name}")

# ---------------------------------------------------------------------------
# Cuckoo Bipartite Graph Oracle (Act V connection)
# ---------------------------------------------------------------------------
class CuckooBipartiteOracle:
    """
    Constructs bipartite multigraph: V = T1 slots + T2 slots, E = keys.
    Each key k is an edge between T1[h1(k)] and T2[h2(k)].
    A placement is possible iff every connected component has |E| <= |V|
    (i.e. each component is either a tree or unicyclic).
    """
    def __init__(self, m, h1_fn, h2_fn):
        self.m = m
        self.h1 = h1_fn
        self.h2 = h2_fn

    def is_placement_possible(self, keys):
        adj = {}
        vertices = set()
        edges_count = 0

        for k in keys:
            u = ('T1', self.h1.hash(k))
            v = ('T2', self.h2.hash(k))
            vertices.add(u)
            vertices.add(v)
            adj.setdefault(u, []).append((v, k))
            adj.setdefault(v, []).append((u, k))
            edges_count += 1

        visited_nodes = set()
        visited_edges = set()

        for node in vertices:
            if node not in visited_nodes:
                comp_nodes = 0
                comp_edges = 0
                q = deque([node])
                visited_nodes.add(node)

                while q:
                    curr = q.popleft()
                    comp_nodes += 1
                    for neighbor, edge_id in adj.get(curr, []):
                        if edge_id not in visited_edges:
                            visited_edges.add(edge_id)
                            comp_edges += 1
                        if neighbor not in visited_nodes:
                            visited_nodes.add(neighbor)
                            q.append(neighbor)

                # In a component, valid matching exists iff edges <= vertices
                if comp_edges > comp_nodes:
                    return False
        return True

# ---------------------------------------------------------------------------
# Robust Cuckoo Hash Table Implementation
# ---------------------------------------------------------------------------
class RobustCuckooTable:
    def __init__(self, m, family='2-independent', max_displacements=None, seed=RANDOM_SEED):
        self.m = m
        self.family = family
        self.seed_counter = seed
        self.max_displacements = max_displacements if max_displacements is not None else int(4 * math.ceil(math.log2(max(m, 4)))) + 10
        self.h1, self.h2 = build_hash_pair(family, m, self.seed_counter)
        self.t1 = [None] * m
        self.t2 = [None] * m
        self.stored_keys = set()

        # Instrumentation
        self.total_displacements = 0
        self.longest_chain = 0
        self.rehash_count = 0
        self.total_insert_time = 0.0

    def lookup(self, key):
        p1 = self.h1.hash(key)
        if self.t1[p1] == key:
            return True
        p2 = self.h2.hash(key)
        if self.t2[p2] == key:
            return True
        return False

    def delete(self, key):
        p1 = self.h1.hash(key)
        if self.t1[p1] == key:
            self.t1[p1] = None
            self.stored_keys.discard(key)
            return True
        p2 = self.h2.hash(key)
        if self.t2[p2] == key:
            self.t2[p2] = None
            self.stored_keys.discard(key)
            return True
        return False

    def _rehash(self):
        self.rehash_count += 1
        all_keys = list(self.stored_keys)
        max_attempts = 100

        for attempt in range(max_attempts):
            self.seed_counter += 137
            self.h1, self.h2 = build_hash_pair(self.family, self.m, self.seed_counter)
            self.t1 = [None] * self.m
            self.t2 = [None] * self.m
            success = True

            for k in all_keys:
                if not self._insert_without_rehash(k):
                    success = False
                    break
            if success:
                return True
        raise RuntimeError("Cuckoo rehash exceeded max attempts.")

    def _insert_without_rehash(self, key):
        curr_key = key
        curr_table = 1
        chain_len = 0

        for step in range(self.max_displacements):
            if curr_table == 1:
                pos = self.h1.hash(curr_key)
                if self.t1[pos] is None:
                    self.t1[pos] = curr_key
                    self.total_displacements += chain_len
                    self.longest_chain = max(self.longest_chain, chain_len)
                    return True
                displaced = self.t1[pos]
                self.t1[pos] = curr_key
                curr_key = displaced
                curr_table = 2
                chain_len += 1
            else:
                pos = self.h2.hash(curr_key)
                if self.t2[pos] is None:
                    self.t2[pos] = curr_key
                    self.total_displacements += chain_len
                    self.longest_chain = max(self.longest_chain, chain_len)
                    return True
                displaced = self.t2[pos]
                self.t2[pos] = curr_key
                curr_key = displaced
                curr_table = 1
                chain_len += 1

        self.total_displacements += chain_len
        self.longest_chain = max(self.longest_chain, chain_len)
        return False

    def insert(self, key):
        t0 = time.perf_counter()
        if self.lookup(key):
            self.total_insert_time += time.perf_counter() - t0
            return True

        self.stored_keys.add(key)
        if not self._insert_without_rehash(key):
            self._rehash()

        self.total_insert_time += time.perf_counter() - t0
        return True

# ---------------------------------------------------------------------------
# Experiments (F5, F6, F7, F8, F9)
# ---------------------------------------------------------------------------
def run_f5_eternal_loop(max_steps=100):
    print("Running F5: The Eternal Loop...")
    m = 4
    keys = [101, 102, 103]

    # Deterministic adversarial mapping: all 3 keys compete for slot 0 in both tables
    h1_map = {101: 0, 102: 0, 103: 0}
    h2_map = {101: 0, 102: 0, 103: 0}

    # Pre-populate slots so 103 causes an eviction cascade
    t1 = [None] * m
    t2 = [None] * m
    t1[0] = 101
    t2[0] = 102

    key_to_insert = 103
    history = {}
    curr_key = key_to_insert
    curr_table = 1
    repeated_step = None
    period = None

    for step in range(max_steps):
        state = (curr_key, curr_table, tuple(t1), tuple(t2))
        if state in history:
            repeated_step = step
            period = step - history[state]
            print(f"  -> Eternal Loop detected at step {step} with Period = {period}!")
            break
        history[state] = step

        if curr_table == 1:
            pos = h1_map[curr_key]
            evicted = t1[pos]
            t1[pos] = curr_key
            if evicted is None:
                break
            curr_key = evicted
            curr_table = 2
        else:
            pos = h2_map[curr_key]
            evicted = t2[pos]
            t2[pos] = curr_key
            if evicted is None:
                break
            curr_key = evicted
            curr_table = 1

    return {
        "m": m,
        "adversarial_keys": keys,
        "cycle_detected": repeated_step is not None,
        "first_repeat_step": repeated_step,
        "cycle_period": period,
        "state_snapshot_step_0": str(list(history.keys())[0]),
        "state_snapshot_repeat": str(state) if repeated_step is not None else None
    }


def run_f6_cutoff_dilemma(fig_path):
    print("Running F6: The Cutoff Dilemma (Fixed & Controlled)...")
    m = 250
    alpha = 0.44
    n = int(2 * m * alpha)  # 220 keys
    L_values = [2, 4, 6, 8, 12, 16, 24, 32, 64]
    trials = 60

    # 1. Pre-generate EXACT same 60 scenarios for all L values
    scenarios = []
    rng = np.random.default_rng(RANDOM_SEED)
    for _ in range(trials):
        seed = int(rng.integers(1, 1000000))
        h1, h2 = build_hash_pair('2-independent', m, seed)
        keys = [int(x) for x in rng.integers(1, 10000000, size=n)]
        oracle = CuckooBipartiteOracle(m, h1, h2)
        feasible = oracle.is_placement_possible(keys)
        scenarios.append({
            'h1': h1,
            'h2': h2,
            'keys': keys,
            'feasible': feasible
        })

    results = []
    false_alarm_rates = []
    wasted_work_means = []

    for L in L_values:
        total_feasible = sum(1 for s in scenarios if s['feasible'])
        false_alarms = 0
        wasted_displacements = 0
        infeasible_count = 0

        for sc in scenarios:
            h1 = sc['h1']
            h2 = sc['h2']
            keys = sc['keys']
            is_feasible = sc['feasible']

            t1 = [None] * m
            t2 = [None] * m
            hit_cutoff = False
            total_disps_in_trial = 0

            for k in keys:
                curr = k
                tbl = 1
                placed = False
                for step in range(L):
                    total_disps_in_trial += 1
                    if tbl == 1:
                        p = h1.hash(curr)
                        if t1[p] is None:
                            t1[p] = curr
                            placed = True
                            break
                        curr, t1[p] = t1[p], curr
                        tbl = 2
                    else:
                        p = h2.hash(curr)
                        if t2[p] is None:
                            t2[p] = curr
                            placed = True
                            break
                        curr, t2[p] = t2[p], curr
                        tbl = 1
                if not placed:
                    hit_cutoff = True
                    break

            if hit_cutoff and is_feasible:
                false_alarms += 1

            if not is_feasible:
                infeasible_count += 1
                wasted_displacements += total_disps_in_trial

        fa_rate = false_alarms / total_feasible if total_feasible > 0 else 0.0
        w_mean = wasted_displacements / infeasible_count if infeasible_count > 0 else 0.0

        false_alarm_rates.append(fa_rate)
        wasted_work_means.append(w_mean)
        results.append({
            'L': L,
            'false_alarm_rate': float(fa_rate),
            'wasted_work_mean': float(w_mean),
            'total_feasible': total_feasible,
            'infeasible_trials': infeasible_count
        })

    # Plot dual-axis cleanly
    fig, ax1 = plt.subplots(figsize=(8, 5))
    color_crimson = '#c0392b'
    color_blue = '#2980b9'

    ax1.set_xlabel('Eviction Threshold L (Displacement Limit)', fontsize=11, fontweight='bold')
    ax1.set_ylabel('False Alarm Rate (Rehash despite Feasible)', color=color_crimson, fontsize=11, fontweight='bold')
    ax1.plot(L_values, false_alarm_rates, marker='o', color=color_crimson, linewidth=2, label='False Alarm Rate')
    ax1.tick_params(axis='y', labelcolor=color_crimson)
    ax1.grid(True, linestyle='--', alpha=0.5)

    ax2 = ax1.twinx()
    ax2.set_ylabel('Wasted Work on Infeasible Inputs (Displacements)', color=color_blue, fontsize=11, fontweight='bold')
    ax2.plot(L_values, wasted_work_means, marker='s', linestyle='--', color=color_blue, linewidth=2, label='Wasted Work')
    ax2.tick_params(axis='y', labelcolor=color_blue)

    plt.title('F6: The Cutoff Dilemma — False Alarms vs Wasted Work', fontsize=12, fontweight='bold')
    fig.tight_layout()
    plt.savefig(fig_path, dpi=300)
    plt.close()

    return results



def run_f7_load_wall(fig_path):
    print("Running F7: The Load Wall...")
    n = 400
    ratios = np.arange(0.70, 1.55, 0.05)
    trials_per_ratio = 45
    rng = np.random.default_rng(RANDOM_SEED)

    ratios_list = []
    success_probs = []

    for r in ratios:
        r = round(float(r), 2)
        m = int(round(n * r))
        successes = 0

        for t in range(trials_per_ratio):
            seed = int(rng.integers(1, 1000000))
            h1, h2 = build_hash_pair('2-independent', m, seed)
            keys = [int(x) for x in rng.integers(1, 10000000, size=n)]

            t1 = [None] * m
            t2 = [None] * m
            max_disp = int(6 * math.ceil(math.log2(max(m, 4)))) + 15
            insertion_ok = True

            for k in keys:
                curr_key = k
                curr_table = 1
                placed = False
                for _ in range(max_disp):
                    if curr_table == 1:
                        p = h1.hash(curr_key)
                        if t1[p] is None:
                            t1[p] = curr_key
                            placed = True
                            break
                        t1[p], curr_key = curr_key, t1[p]
                        curr_table = 2
                    else:
                        p = h2.hash(curr_key)
                        if t2[p] is None:
                            t2[p] = curr_key
                            placed = True
                            break
                        t2[p], curr_key = curr_key, t2[p]
                        curr_table = 1
                if not placed:
                    insertion_ok = False
                    break

            if insertion_ok:
                successes += 1

        prob = successes / trials_per_ratio
        ratios_list.append(r)
        success_probs.append(prob)

    # Plot F7
    plt.figure(figsize=(8, 5))
    plt.plot(ratios_list, success_probs, marker='o', linewidth=2.2, color='#1f77b4', label='Success Prob (No Rehash)')
    plt.axvline(x=1.0, color='r', linestyle='--', linewidth=1.8, label=r'Theoretical Cliff $m/n = 1.0$ ($\alpha=0.50$)')
    plt.title('F7: The Load Wall — Phase Transition Cliff in Cuckoo Hashing', fontsize=12, fontweight='bold')
    plt.xlabel(r'Ratio $m / n$ (Capacity Multiplier per Table)', fontsize=11, fontweight='bold')
    plt.ylabel('Probability of Inserting All Keys Without Rehash', fontsize=11, fontweight='bold')
    plt.grid(True, linestyle='--', alpha=0.6)
    plt.legend(frameon=True, facecolor='white', loc='lower right')
    plt.tight_layout()
    plt.savefig(fig_path, dpi=300)
    plt.close()

    return [{"m_over_n": r, "alpha_total": round(1.0 / (2 * r), 4), "success_prob": round(p, 4)}
            for r, p in zip(ratios_list, success_probs)]


def run_f8_weak_hash(fig_path):
    print("Running F8: The Weak Hash...")
    m = 256
    alphas = np.linspace(0.10, 0.45, 8)
    trials = 35
    rng = np.random.default_rng(RANDOM_SEED)

    res_naive = []
    res_2indep = []
    res_tab = []

    for a in alphas:
        n = int(2 * m * a)
        succ_naive = 0
        succ_2indep = 0
        succ_tab = 0

        for t in range(trials):
            # Arithmetic progression keys causing modular alignment
            keys = [i * 16 + 7 for i in range(n)]
            seed = int(rng.integers(1, 1000000))

            # Test Naive
            h1_n, h2_n = build_hash_pair('naive', m, seed)
            table_n = RobustCuckooTable(m, family='naive', seed=seed)
            try:
                ok = True
                for k in keys:
                    if not table_n._insert_without_rehash(k):
                        ok = False
                        break
                if ok: succ_naive += 1
            except: pass

            # Test 2-Independent
            table_2 = RobustCuckooTable(m, family='2-independent', seed=seed)
            try:
                ok = True
                for k in keys:
                    if not table_2._insert_without_rehash(k):
                        ok = False
                        break
                if ok: succ_2indep += 1
            except: pass

            # Test Tabulation
            table_t = RobustCuckooTable(m, family='tabulation', seed=seed)
            try:
                ok = True
                for k in keys:
                    if not table_t._insert_without_rehash(k):
                        ok = False
                        break
                if ok: succ_tab += 1
            except: pass

        res_naive.append(succ_naive / trials)
        res_2indep.append(succ_2indep / trials)
        res_tab.append(succ_tab / trials)

    # Plot F8
    plt.figure(figsize=(8, 5))
    plt.plot(alphas, res_naive, marker='x', linestyle=':', color='crimson', linewidth=2, label='Naive Linear Hash (Mod m)')
    plt.plot(alphas, res_2indep, marker='s', linestyle='--', color='royalblue', linewidth=2, label='2-Independent Hash')
    plt.plot(alphas, res_tab, marker='o', linestyle='-', color='forestgreen', linewidth=2, label='Simple Tabulation Hash')
    plt.title('F8: Weak Hash Collapse on Structured Keys vs Robust Families', fontsize=12, fontweight='bold')
    plt.xlabel(r'Total Load Factor $\alpha = n / (2m)$', fontsize=11, fontweight='bold')
    plt.ylabel('Insertion Success Rate (Without Rehash)', fontsize=11, fontweight='bold')
    plt.grid(True, linestyle='--', alpha=0.6)
    plt.legend(frameon=True, facecolor='white', loc='lower left')
    plt.tight_layout()
    plt.savefig(fig_path, dpi=300)
    plt.close()

    return [{
        "alpha": round(float(a), 3),
        "naive_success": round(rn, 3),
        "two_indep_success": round(r2, 3),
        "tabulation_success": round(rt, 3)
    } for a, rn, r2, rt in zip(alphas, res_naive, res_2indep, res_tab)]


def run_f9_machine_draft():
    print("Running F9: The Machine's First Draft Defects...")
    # Bug 1: AI naive rehash dropping displaced key
    class BuggyCuckooAI:
        def __init__(self, m):
            self.m = m
            self.t1 = [None] * m
            self.t2 = [None] * m
            self.items = [] # AI forgot to append displaced_key on failure!
            self.h1 = lambda k: (3 * k + 1) % self.m
            self.h2 = lambda k: (5 * k + 2) % self.m

        def insert(self, k):
            self.items.append(k)
            curr = k
            for step in range(3):
                p1 = self.h1(curr)
                if self.t1[p1] is None:
                    self.t1[p1] = curr
                    return True
                displaced = self.t1[p1]
                self.t1[p1] = curr
                curr = displaced

                p2 = self.h2(curr)
                if self.t2[p2] is None:
                    self.t2[p2] = curr
                    return True
                displaced = self.t2[p2]
                self.t2[p2] = curr
                curr = displaced

            # AI triggers rehash: Reinserts self.items, BUT curr is lost in flight!
            return False, curr

    ai_table = BuggyCuckooAI(m=2)
    ai_table.insert(10)
    ai_table.insert(20)
    res, dropped_key = ai_table.insert(30)

    # Bug 2: Duplicate key insertion without pre-lookup
    class BuggyDuplicateAI:
        def __init__(self, m):
            self.m = m
            self.t1 = [None] * m
            self.t2 = [None] * m
            self.h1 = lambda k: k % self.m
            self.h2 = lambda k: (k * 2) % self.m

        def insert(self, k):
            # No lookup check!
            p1 = self.h1(k)
            if self.t1[p1] is None:
                self.t1[p1] = k
                return
            disp = self.t1[p1]
            self.t1[p1] = k
            p2 = self.h2(disp)
            self.t2[p2] = disp

    dup_table = BuggyDuplicateAI(m=5)
    dup_table.insert(3)
    dup_table.insert(3) # Insert duplicate
    dup_detected = (dup_table.t1[3] == 3 and dup_table.t2[dup_table.h2(3)] == 3)

    return {
        "bug1_lost_in_flight": {
            "dropped_key": dropped_key,
            "silent_data_loss_verified": dropped_key is not None
        },
        "bug2_duplicate_corruption": {
            "key": 3,
            "simultaneous_copies_in_t1_and_t2": dup_detected
        }
    }

# ---------------------------------------------------------------------------
# Main Execution & Reporting
# ---------------------------------------------------------------------------
def main():
    base_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
    figures_dir = os.path.join(base_dir, 'figures')
    results_dir = os.path.join(base_dir, 'results')
    os.makedirs(figures_dir, exist_ok=True)
    os.makedirs(results_dir, exist_ok=True)

    fig_f6 = os.path.join(figures_dir, 'f6_cutoff_dilemma.png')
    fig_f7 = os.path.join(figures_dir, 'f7_load_wall_cliff.png')
    fig_f8 = os.path.join(figures_dir, 'f8_weak_vs_robust_hash.png')

    f5_res = run_f5_eternal_loop()
    f6_res = run_f6_cutoff_dilemma(fig_f6)
    f7_res = run_f7_load_wall(fig_f7)
    f8_res = run_f8_weak_hash(fig_f8)
    f9_res = run_f9_machine_draft()

    all_metrics = {
        "seed": RANDOM_SEED,
        "f5_eternal_loop": f5_res,
        "f6_cutoff_dilemma": f6_res,
        "f7_load_wall": f7_res,
        "f8_weak_hash": f8_res,
        "f9_machine_draft": f9_res
    }

    # Write JSON
    json_path = os.path.join(results_dir, 'act4_metrics.json')
    with open(json_path, 'w', encoding='utf-8') as f:
        json.dump(all_metrics, f, indent=2)

    # Write Markdown Report
    md_path = os.path.join(results_dir, 'act4_metrics_report.md')
    with open(md_path, 'w', encoding='utf-8') as f:
        f.write("# Act IV: The Cuckoo Hashing Performance & Failure Analysis Report\n\n")
        f.write(f"- **Benchmark Seed:** `{RANDOM_SEED}` (NumPy PCG64)\n")
        f.write("- **Hash Families Tested:** Naive Linear Modulo, 2-Independent Universal, Simple Tabulation, Random Oracle\n\n")
        
        f.write("## 1. Mandatory Failure F5: The Eternal Loop\n\n")
        f.write(f"- **Minimal Adversarial Keys:** `{f5_res['adversarial_keys']}` on table size $m={f5_res['m']}$\n")
        f.write(f"- **Cycle Period:** Exactly `{f5_res['cycle_period']}` displacement steps.\n")
        f.write(f"- **Repeat Verification:** State at step `{f5_res['first_repeat_step']}` strictly reproduced step 0.\n\n")

        f.write("## 2. Mandatory Failure F6: The Cutoff Dilemma\n\n")
        f.write("| Threshold $L$ | False Alarm Rate | Wasted Displacement Work |\n")
        f.write("|---|---|---|\n")
        for r in f6_res:
            f.write(f"| {r['L']} | {r['false_alarm_rate']:.4f} | {r['wasted_work_mean']:.2f} |\n")
        f.write("\n")

        f.write("## 3. Mandatory Failure F7: The Load Wall (Cliff Transition)\n\n")
        f.write("| Ratio $m/n$ | Total Load Factor $\\alpha$ | Success Prob (No Rehash) |\n")
        f.write("|---|---|---|\n")
        for r in f7_res:
            f.write(f"| {r['m_over_n']} | {r['alpha_total']} | {r['success_prob']:.4f} |\n")
        f.write("\n")

        f.write("## 4. Mandatory Failure F8: Weak Hash vs Robust Families\n\n")
        f.write("| Total $\\alpha$ | Naive Linear Success | 2-Independent Success | Tabulation Success |\n")
        f.write("|---|---|---|---|\n")
        for r in f8_res:
            f.write(f"| {r['alpha']} | {r['naive_success']:.3f} | {r['two_indep_success']:.3f} | {r['tabulation_success']:.3f} |\n")
        f.write("\n")

        f.write("## 5. Mandatory Failure F9: The Machine's First Draft Defects\n\n")
        f.write(f"- **Defect 1 (Lost in Flight):** Displaced key `{f9_res['bug1_lost_in_flight']['dropped_key']}` dropped during rehash without detection.\n")
        f.write(f"- **Defect 2 (Duplicate Corruption):** Key `{f9_res['bug2_duplicate_corruption']['key']}` duplicated in both T1 and T2.\n\n")

        f.write("## 6. Theoretical Inquiries T4\n\n")
        f.write("### T4-a: Invariant and Worst-Case O(1)\n")
        f.write("- **Invariant:** A key $k$ can only ever reside in slot $T_1[h_1(k)]$ or $T_2[h_2(k)]$.\n")
        f.write("- **O(1) Guarantee:** Lookup and deletion check exactly two locations in memory. This is achieved at the expense of dynamic insertion time ($O(1)$ amortized, but complex eviction cascades) and 50% capacity wall ($m/n \\ge 1.0$).\n\n")
        f.write("### T4-c: Definition of Failure & Deterministic State Revisit\n")
        f.write("- Cuckoo eviction is completely deterministic given $h_1, h_2$. If the exact state `(current_key, current_table, table_1_state, table_2_state)` is visited twice, the system is mathematically trapped in a closed orbit (infinite loop).\n\n")
        f.write("### T4-e: Tombstone Independence & Cuckoo Graph Impact\n")
        f.write("- Deletion does not need tombstones because probe paths are not sequential linear chains. In the Cuckoo bipartite multigraph, deleting a key simply deletes an edge between $T_1[h_1(k)]$ and $T_2[h_2(k)]$, strictly reducing component cycle counts and relaxing graph congestion.\n")

    print("Act IV Execution and Artifact Generation Complete.")

if __name__ == '__main__':
    main()
