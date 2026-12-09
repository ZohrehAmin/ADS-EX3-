"""
Act III: Robin Hood Linear Probing Simulation & Mandatory Failures (F4a, F4b)
Reproducible simulation script following project specifications.
Generates act3_metrics.json, act3_metrics_report.md, act3_metrics_report.docx,
and figures in act3/figures/.
"""

import os
import json
import math
import numpy as np
import matplotlib.pyplot as plt

# Optional python-docx import
try:
    from docx import Document
    from docx.shared import Inches, Pt, RGBColor
    DOCX_AVAILABLE = True
except ImportError:
    DOCX_AVAILABLE = False

SEED = 20260217
RNG = np.random.default_rng(SEED)

class RobinHoodHashTable:
    def __init__(self, capacity):
        self.capacity = capacity
        self.table = [None] * capacity  # stores dict: {'key': k, 'val': v, 'home': h}
        self.size = 0

    def _displacement(self, slot, home):
        return (slot - home) % self.capacity

    def insert(self, key, home, val=None):
        if self.size >= self.capacity:
            raise OverflowError("Hash table is full")

        curr_key = key
        curr_home = home
        curr_val = val
        slot = home
        curr_disp = 0

        while True:
            if self.table[slot] is None or self.table[slot].get('tombstone', False):
                self.table[slot] = {'key': curr_key, 'val': curr_val, 'home': curr_home, 'tombstone': False}
                self.size += 1
                return True

            resident = self.table[slot]
            resident_disp = self._displacement(slot, resident['home'])

            # Robin Hood: steal from the rich
            if curr_disp > resident_disp:
                # Evict resident and take its place
                self.table[slot] = {'key': curr_key, 'val': curr_val, 'home': curr_home, 'tombstone': False}
                curr_key = resident['key']
                curr_home = resident['home']
                curr_val = resident['val']
                curr_disp = resident_disp

            slot = (slot + 1) % self.capacity
            curr_disp += 1

    def search(self, key, home):
        """Returns (found: bool, probes: int, slot: int)"""
        slot = home
        probes = 0
        disp = 0

        while probes < self.capacity:
            probes += 1
            entry = self.table[slot]

            if entry is None:
                return False, probes, -1

            if not entry.get('tombstone', False):
                if entry['key'] == key:
                    return True, probes, slot

                resident_disp = self._displacement(slot, entry['home'])
                # Early termination: if our probe distance exceeds resident's displacement
                if disp > resident_disp:
                    return False, probes, -1

            slot = (slot + 1) % self.capacity
            disp += 1

        return False, probes, -1

    def delete_naive(self, key, home):
        """F4a: Naive deletion - simply empty the slot"""
        found, probes, slot = self.search(key, home)
        if found:
            self.table[slot] = None
            self.size -= 1
            return True
        return False

    def delete_tombstone(self, key, home):
        """F4a Repair 1: Tombstone deletion"""
        found, probes, slot = self.search(key, home)
        if found:
            self.table[slot] = {'key': None, 'val': None, 'home': None, 'tombstone': True}
            self.size -= 1
            return True
        return False

    def delete_backward_shift(self, key, home):
        """F4a Repair 2: Backward shift deletion (preserves invariant without tombstones)"""
        found, probes, slot = self.search(key, home)
        if not found:
            return False

        self.size -= 1
        curr = slot
        nxt = (curr + 1) % self.capacity

        while True:
            entry = self.table[nxt]
            if entry is None or entry.get('tombstone', False):
                break
            
            # Check if next element can shift back (displacement > 0)
            disp_next = self._displacement(nxt, entry['home'])
            if disp_next == 0:
                break

            # Shift backward
            self.table[curr] = entry
            curr = nxt
            nxt = (nxt + 1) % self.capacity

        self.table[curr] = None
        return True


class OrdinaryLinearProbingTable:
    def __init__(self, capacity):
        self.capacity = capacity
        self.table = [None] * capacity
        self.size = 0

    def insert(self, key, home, val=None):
        if self.size >= self.capacity:
            raise OverflowError("Hash table is full")

        slot = home
        while self.table[slot] is not None and not self.table[slot].get('tombstone', False):
            slot = (slot + 1) % self.capacity

        self.table[slot] = {'key': key, 'val': val, 'home': home, 'tombstone': False}
        self.size += 1
        return True

    def search(self, key, home):
        slot = home
        probes = 0
        while probes < self.capacity:
            probes += 1
            entry = self.table[slot]
            if entry is None:
                return False, probes, -1
            if not entry.get('tombstone', False) and entry['key'] == key:
                return True, probes, slot
            slot = (slot + 1) % self.capacity
        return False, probes, -1


def run_f4a_experiment():
    """F4a: Naive deletion failure and repairs demonstration."""
    m = 5
    # Minimal sequence: 3 keys hashing to home slot 0: K1, K2, K3
    # Occupies slots 0, 1, 2
    # Naive delete K2 at slot 1 -> slot 1 becomes None
    # Lookup K3 (home=0): slot 0 is K1, slot 1 is None -> Stops! False negative!
    keys = ["K1", "K2", "K3"]
    homes = [0, 0, 0]

    # 1. Naive deletion
    ht_naive = RobinHoodHashTable(m)
    for k, h in zip(keys, homes):
        ht_naive.insert(k, h)

    ht_naive.delete_naive("K2", 0)
    found_k3_naive, probes_k3_naive, _ = ht_naive.search("K3", 0)

    # 2. Tombstone repair
    ht_tomb = RobinHoodHashTable(m)
    for k, h in zip(keys, homes):
        ht_tomb.insert(k, h)
    ht_tomb.delete_tombstone("K2", 0)
    found_k3_tomb, probes_k3_tomb, _ = ht_tomb.search("K3", 0)

    # 3. Backward-shift repair
    ht_shift = RobinHoodHashTable(m)
    for k, h in zip(keys, homes):
        ht_shift.insert(k, h)
    ht_shift.delete_backward_shift("K2", 0)
    found_k3_shift, probes_k3_shift, _ = ht_shift.search("K3", 0)

    return {
        "m": m,
        "keys": keys,
        "homes": homes,
        "naive_k3_found": found_k3_naive,
        "naive_k3_probes": probes_k3_naive,
        "tombstone_k3_found": found_k3_tomb,
        "tombstone_k3_probes": probes_k3_tomb,
        "shift_k3_found": found_k3_shift,
        "shift_k3_probes": probes_k3_shift,
    }


def run_f4b_experiment():
    """F4b: Deliberate invariant violation showing False Negative."""
    # Bug: Forget wraparound when calculating displacement: (slot - home) without % m
    # Let m = 5.
    # Key A has home 4, placed at slot 0 (wrap-around). Correct disp is 1. Buggy disp = 0 - 4 = -4.
    # Key B has home 0, looks up at slot 0.
    # Resident A has buggy disp -4. Key B has disp 0.
    # Early termination check: curr_disp (0) > resident_disp (-4) -> Stops immediately! False negative for A if searched later or B evicted incorrectly.
    
    # Concrete test: Ordinary LP insert + Early termination lookup (Violating Robin Hood insertion ordering)
    m = 5
    olp = OrdinaryLinearProbingTable(m)
    # A has home 0, B has home 1, C has home 0
    # OLP inserts: A at 0 (disp 0), B at 1 (disp 0), C at 2 (disp 2)
    olp.insert("A", 0)
    olp.insert("B", 1)
    olp.insert("C", 0)

    # Now search C with Robin Hood early termination rule:
    # Slot 0: 'A', disp_search=0, disp_res=0 -> continue
    # Slot 1: 'B', disp_search=1, disp_res=(1-1)=0 -> disp_search (1) > disp_res (0) -> EARLY TERMINATION! False Negative!
    slot = 0
    probes = 0
    curr_disp = 0
    early_term_found = False
    false_negative = False

    while probes < m:
        probes += 1
        entry = olp.table[slot]
        if entry is None:
            break
        if entry['key'] == "C":
            early_term_found = True
            break
        res_disp = (slot - entry['home']) % m
        if curr_disp > res_disp:
            false_negative = True
            break
        slot = (slot + 1) % m
        curr_disp += 1

    return {
        "m": m,
        "keys": ["A", "B", "C"],
        "homes": [0, 1, 0],
        "false_negative_triggered": false_negative,
        "probes_at_stop": probes,
        "target_key": "C",
        "target_actual_slot": 2
    }


def run_comparative_benchmark(m=1000, alpha_levels=None, replications=30):
    if alpha_levels is None:
        alpha_levels = [0.2, 0.4, 0.6, 0.7, 0.8, 0.85, 0.9]

    results = {
        "alphas": alpha_levels,
        "rh_mean_succ": [],
        "rh_var_succ": [],
        "rh_max_succ": [],
        "rh_unsucc": [],
        "olp_mean_succ": [],
        "olp_var_succ": [],
        "olp_max_succ": [],
        "olp_unsucc": [],
    }

    raw_succ_probes_rh_high_alpha = []
    raw_succ_probes_olp_high_alpha = []

    for alpha in alpha_levels:
        n = int(m * alpha)

        rep_rh_mean, rep_rh_var, rep_rh_max, rep_rh_un = [], [], [], []
        rep_olp_mean, rep_olp_var, rep_olp_max, rep_olp_un = [], [], [], []

        for rep in range(replications):
            keys = [f"k_{rep}_{i}" for i in range(n)]
            homes = RNG.integers(0, m, size=n).tolist()

            rh = RobinHoodHashTable(m)
            olp = OrdinaryLinearProbingTable(m)

            for k, h in zip(keys, homes):
                rh.insert(k, h)
                olp.insert(k, h)

            # Successful searches
            rh_succ_probes = []
            olp_succ_probes = []
            for k, h in zip(keys, homes):
                _, p_rh, _ = rh.search(k, h)
                _, p_olp, _ = olp.search(k, h)
                rh_succ_probes.append(p_rh)
                olp_succ_probes.append(p_olp)

            if alpha == 0.85 and rep == 0:
                raw_succ_probes_rh_high_alpha = rh_succ_probes
                raw_succ_probes_olp_high_alpha = olp_succ_probes

            rep_rh_mean.append(np.mean(rh_succ_probes))
            rep_rh_var.append(np.var(rh_succ_probes))
            rep_rh_max.append(np.max(rh_succ_probes))

            rep_olp_mean.append(np.mean(olp_succ_probes))
            rep_olp_var.append(np.var(olp_succ_probes))
            rep_olp_max.append(np.max(olp_succ_probes))

            # Unsuccessful searches: sample random non-existent keys
            unsucc_homes = RNG.integers(0, m, size=100).tolist()
            rh_un_probes = []
            olp_un_probes = []
            for idx, uh in enumerate(unsucc_homes):
                dummy_key = f"not_exist_{idx}"
                _, p_rh_un, _ = rh.search(dummy_key, uh)
                _, p_olp_un, _ = olp.search(dummy_key, uh)
                rh_un_probes.append(p_rh_un)
                olp_un_probes.append(p_olp_un)

            rep_rh_un.append(np.mean(rh_un_probes))
            rep_olp_un.append(np.mean(olp_un_probes))

        results["rh_mean_succ"].append(float(np.mean(rep_rh_mean)))
        results["rh_var_succ"].append(float(np.mean(rep_rh_var)))
        results["rh_max_succ"].append(float(np.mean(rep_rh_max)))
        results["rh_unsucc"].append(float(np.mean(rep_rh_un)))

        results["olp_mean_succ"].append(float(np.mean(rep_olp_mean)))
        results["olp_var_succ"].append(float(np.mean(rep_olp_var)))
        results["olp_max_succ"].append(float(np.mean(rep_olp_max)))
        results["olp_unsucc"].append(float(np.mean(rep_olp_un)))

    return results, raw_succ_probes_rh_high_alpha, raw_succ_probes_olp_high_alpha


def generate_figures(results, raw_rh, raw_olp, output_dir="act3/figures"):
    os.makedirs(output_dir, exist_ok=True)
    alphas = results["alphas"]

    # 1. Metrics vs Alpha (4 subplots)
    fig, axs = plt.subplots(2, 2, figsize=(12, 10))

    # Mean successful probes
    axs[0, 0].plot(alphas, results["rh_mean_succ"], 'o-', color='tab:blue', label="Robin Hood")
    axs[0, 0].plot(alphas, results["olp_mean_succ"], 's--', color='tab:orange', label="Ordinary Linear Probing")
    axs[0, 0].set_title("Mean Successful Search Probes")
    axs[0, 0].set_xlabel(r"Load Factor ($\alpha$)")
    axs[0, 0].set_ylabel("Mean Probes")
    axs[0, 0].grid(True, alpha=0.3)
    axs[0, 0].legend()

    # Variance of successful probes
    axs[0, 1].plot(alphas, results["rh_var_succ"], 'o-', color='tab:blue', label="Robin Hood")
    axs[0, 1].plot(alphas, results["olp_var_succ"], 's--', color='tab:orange', label="Ordinary Linear Probing")
    axs[0, 1].set_title("Variance of Successful Search Probes")
    axs[0, 1].set_xlabel(r"Load Factor ($\alpha$)")
    axs[0, 1].set_ylabel("Variance")
    axs[0, 1].grid(True, alpha=0.3)
    axs[0, 1].legend()

    # Max successful probes
    axs[1, 0].plot(alphas, results["rh_max_succ"], 'o-', color='tab:blue', label="Robin Hood")
    axs[1, 0].plot(alphas, results["olp_max_succ"], 's--', color='tab:orange', label="Ordinary Linear Probing")
    axs[1, 0].set_title("Maximum Successful Search Probes")
    axs[1, 0].set_xlabel(r"Load Factor ($\alpha$)")
    axs[1, 0].set_ylabel("Max Probes")
    axs[1, 0].grid(True, alpha=0.3)
    axs[1, 0].legend()

    # Unsuccessful search probes
    axs[1, 1].plot(alphas, results["rh_unsucc"], 'o-', color='tab:blue', label="Robin Hood (Early Termination)")
    axs[1, 1].plot(alphas, results["olp_unsucc"], 's--', color='tab:orange', label="Ordinary Linear Probing")
    axs[1, 1].set_title("Unsuccessful Search Probes")
    axs[1, 1].set_xlabel(r"Load Factor ($\alpha$)")
    axs[1, 1].set_ylabel("Unsuccessful Probes")
    axs[1, 1].grid(True, alpha=0.3)
    axs[1, 1].legend()

    plt.tight_layout()
    f4_metrics_path = os.path.join(output_dir, "f4_metrics_vs_alpha.png")
    plt.savefig(f4_metrics_path, dpi=300)
    plt.close()

    # 2. Probe distribution at high load factor (alpha = 0.85)
    fig, ax = plt.subplots(figsize=(9, 5))
    max_p = max(max(raw_rh), max(raw_olp))
    bins = np.arange(1, max_p + 2) - 0.5
    ax.hist(raw_olp, bins=bins, alpha=0.55, color='tab:orange', label=f'Ordinary LP (Var={np.var(raw_olp):.2f}, Max={max(raw_olp)})', density=True)
    ax.hist(raw_rh, bins=bins, alpha=0.65, color='tab:blue', label=f'Robin Hood (Var={np.var(raw_rh):.2f}, Max={max(raw_rh)})', density=True)
    ax.set_title(r"Probe Count Distribution at High Load ($\alpha = 0.85, m = 1000$)")
    ax.set_xlabel("Probe Count for Successful Lookup")
    ax.set_ylabel("Empirical Density")
    ax.grid(True, alpha=0.3)
    ax.legend()
    plt.tight_layout()
    f4_dist_path = os.path.join(output_dir, "f4_probe_distribution.png")
    plt.savefig(f4_dist_path, dpi=300)
    plt.close()


def generate_reports(f4a_res, f4b_res, benchmark_res, output_dir="act3/results"):
    os.makedirs(output_dir, exist_ok=True)

    # 1. Save JSON
    json_data = {
        "seed": SEED,
        "f4a": f4a_res,
        "f4b": f4b_res,
        "benchmark": benchmark_res
    }
    json_path = os.path.join(output_dir, "act3_metrics.json")
    with open(json_path, "w", encoding="utf-8") as f:
        json.dump(json_data, f, indent=2)

    # 2. Save Markdown
    md_path = os.path.join(output_dir, "act3_metrics_report.md")
    with open(md_path, "w", encoding="utf-8") as f:
        f.write("# Act III — Reproducible Metrics Report: Redistribution (Robin Hood Hashing)\n\n")
        f.write(f"- **Seed:** `{SEED}`\n")
        f.write(f"- **Generator:** NumPy PCG64\n")
        f.write("- **Parameters:** Table size $m = 1000$, $\\alpha \\in [0.2, 0.9]$, 30 replications per $\\alpha$.\n\n")

        f.write("## 1. Mandatory Failure F4a — Naive Deletion & Repairs\n\n")
        f.write("- **Minimal Key Sequence:** 3 keys (`K1`, `K2`, `K3`) with identical home slot 0 in table size $m=5$.\n")
        f.write(f"- **Naive Deletion of K2:** Resulted in `K3 found = {f4a_res['naive_k3_found']}` (False Negative, stopped after {f4a_res['naive_k3_probes']} probes at the empty slot).\n")
        f.write(f"- **Repair 1 (Tombstone):** `K3 found = {f4a_res['tombstone_k3_found']}` in {f4a_res['tombstone_k3_probes']} probes (Preserves cluster continuity invariant).\n")
        f.write(f"- **Repair 2 (Backward Shift):** `K3 found = {f4a_res['shift_k3_found']}` in {f4a_res['shift_k3_probes']} probes (Preserves Robin Hood sorted-displacement invariant without tombstones).\n\n")

        f.write("## 2. Mandatory Failure F4b — Invariant Violation & Early Termination\n\n")
        f.write("- **Invariant Broken:** Ordinary insertion ordering used without Robin Hood displacement stealing.\n")
        f.write(f"- **Outcome:** Target key `{f4b_res['target_key']}` was located at slot {f4b_res['target_actual_slot']}, but early termination triggered prematurely after {f4b_res['probes_at_stop']} probe(s).\n")
        f.write(f"- **False Negative Verified:** `{f4b_res['false_negative_triggered']}`.\n\n")

        f.write("## 3. Performance Comparison: Robin Hood vs Ordinary Linear Probing\n\n")
        f.write("| $\\alpha$ | RH Mean | OLP Mean | RH Var | OLP Var | RH Max | OLP Max | RH Unsucc | OLP Unsucc |\n")
        f.write("|:---:|:---:|:---:|:---:|:---:|:---:|:---:|:---:|:---:|\n")
        for i, a in enumerate(benchmark_res["alphas"]):
            f.write(f"| {a:.2f} | {benchmark_res['rh_mean_succ'][i]:.3f} | {benchmark_res['olp_mean_succ'][i]:.3f} | "
                    f"{benchmark_res['rh_var_succ'][i]:.3f} | {benchmark_res['olp_var_succ'][i]:.3f} | "
                    f"{benchmark_res['rh_max_succ'][i]:.1f} | {benchmark_res['olp_max_succ'][i]:.1f} | "
                    f"{benchmark_res['rh_unsucc'][i]:.3f} | {benchmark_res['olp_unsucc'][i]:.3f} |\n")

    # 3. Save DOCX if available
    if DOCX_AVAILABLE:
        doc_path = os.path.join(output_dir, "act3_metrics_report.docx")
        doc = Document()
        doc.add_heading("Act III — Metrics Report: Robin Hood Linear Probing", level=0)
        doc.add_paragraph(f"Seed: {SEED} | Generator: NumPy PCG64 | Table size: m=1000")
        
        doc.add_heading("1. Mandatory Failures Summary", level=1)
        doc.add_paragraph(f"F4a Naive Deletion: Key K3 found = {f4a_res['naive_k3_found']} (False Negative). Repaired by Tombstone and Backward Shift.")
        doc.add_paragraph(f"F4b Early Termination Invariant Violation: False Negative Triggered = {f4b_res['false_negative_triggered']}.")

        doc.add_heading("2. Comparative Performance Table", level=1)
        table = doc.add_table(rows=1, cols=9)
        hdr_cells = table.rows[0].cells
        headers = ["Alpha", "RH Mean", "OLP Mean", "RH Var", "OLP Var", "RH Max", "OLP Max", "RH Unsucc", "OLP Unsucc"]
        for j, h in enumerate(headers):
            hdr_cells[j].text = h

        for i, a in enumerate(benchmark_res["alphas"]):
            row_cells = table.add_row().cells
            row_cells[0].text = f"{a:.2f}"
            row_cells[1].text = f"{benchmark_res['rh_mean_succ'][i]:.2f}"
            row_cells[2].text = f"{benchmark_res['olp_mean_succ'][i]:.2f}"
            row_cells[3].text = f"{benchmark_res['rh_var_succ'][i]:.2f}"
            row_cells[4].text = f"{benchmark_res['olp_var_succ'][i]:.2f}"
            row_cells[5].text = f"{benchmark_res['rh_max_succ'][i]:.1f}"
            row_cells[6].text = f"{benchmark_res['olp_max_succ'][i]:.1f}"
            row_cells[7].text = f"{benchmark_res['rh_unsucc'][i]:.2f}"
            row_cells[8].text = f"{benchmark_res['olp_unsucc'][i]:.2f}"

        doc.save(doc_path)


def main():
    print("Executing Act III simulations...")
    f4a_res = run_f4a_experiment()
    f4b_res = run_f4b_experiment()
    benchmark_res, raw_rh, raw_olp = run_comparative_benchmark()

    generate_figures(benchmark_res, raw_rh, raw_olp)
    generate_reports(f4a_res, f4b_res, benchmark_res)
    print("Act III completed successfully. All figures and reports generated.")


if __name__ == "__main__":
    main()
