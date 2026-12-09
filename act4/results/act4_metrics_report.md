# Act IV: The Cuckoo Hashing Performance & Failure Analysis Report

- **Benchmark Seed:** `20260217` (NumPy PCG64)
- **Hash Families Tested:** Naive Linear Modulo, 2-Independent Universal, Simple Tabulation, Random Oracle

## 1. Mandatory Failure F5: The Eternal Loop

- **Minimal Adversarial Keys:** `[101, 102, 103]` on table size $m=4$
- **Cycle Period:** Exactly `6` displacement steps.
- **Repeat Verification:** State at step `6` strictly reproduced step 0.

## 2. Mandatory Failure F6: The Cutoff Dilemma

| Threshold $L$ | False Alarm Rate | Wasted Displacement Work |
|---|---|---|
| 2 | 1.0000 | 83.00 |
| 4 | 0.9828 | 217.00 |
| 6 | 0.7069 | 288.00 |
| 8 | 0.3966 | 326.50 |
| 12 | 0.1724 | 330.50 |
| 16 | 0.0862 | 334.50 |
| 24 | 0.0000 | 342.50 |
| 32 | 0.0000 | 350.50 |
| 64 | 0.0000 | 382.50 |

## 3. Mandatory Failure F7: The Load Wall (Cliff Transition)

| Ratio $m/n$ | Total Load Factor $\alpha$ | Success Prob (No Rehash) |
|---|---|---|
| 0.7 | 0.7143 | 0.0000 |
| 0.75 | 0.6667 | 0.0222 |
| 0.8 | 0.625 | 0.0444 |
| 0.85 | 0.5882 | 0.2444 |
| 0.9 | 0.5556 | 0.4889 |
| 0.95 | 0.5263 | 0.6889 |
| 1.0 | 0.5 | 0.8889 |
| 1.05 | 0.4762 | 0.9556 |
| 1.1 | 0.4545 | 0.8889 |
| 1.15 | 0.4348 | 1.0000 |
| 1.2 | 0.4167 | 1.0000 |
| 1.25 | 0.4 | 0.9556 |
| 1.3 | 0.3846 | 1.0000 |
| 1.35 | 0.3704 | 0.9778 |
| 1.4 | 0.3571 | 1.0000 |
| 1.45 | 0.3448 | 1.0000 |
| 1.5 | 0.3333 | 1.0000 |

## 4. Mandatory Failure F8: Weak Hash vs Robust Families

| Total $\alpha$ | Naive Linear Success | 2-Independent Success | Tabulation Success |
|---|---|---|---|
| 0.1 | 0.000 | 1.000 | 1.000 |
| 0.15 | 0.000 | 0.971 | 1.000 |
| 0.2 | 0.000 | 1.000 | 1.000 |
| 0.25 | 0.000 | 0.971 | 1.000 |
| 0.3 | 0.000 | 1.000 | 1.000 |
| 0.35 | 0.000 | 0.886 | 0.943 |
| 0.4 | 0.000 | 0.771 | 0.857 |
| 0.45 | 0.000 | 0.829 | 0.829 |

## 5. Mandatory Failure F9: The Machine's First Draft Defects

- **Defect 1 (Lost in Flight):** Displaced key `30` dropped during rehash without detection.
- **Defect 2 (Duplicate Corruption):** Key `3` duplicated in both T1 and T2.

## 6. Theoretical Inquiries T4

### T4-a: Invariant and Worst-Case O(1)
- **Invariant:** A key $k$ can only ever reside in slot $T_1[h_1(k)]$ or $T_2[h_2(k)]$.
- **O(1) Guarantee:** Lookup and deletion check exactly two locations in memory. This is achieved at the expense of dynamic insertion time ($O(1)$ amortized, but complex eviction cascades) and 50% capacity wall ($m/n \ge 1.0$).

### T4-c: Definition of Failure & Deterministic State Revisit
- Cuckoo eviction is completely deterministic given $h_1, h_2$. If the exact state `(current_key, current_table, table_1_state, table_2_state)` is visited twice, the system is mathematically trapped in a closed orbit (infinite loop).

### T4-e: Tombstone Independence & Cuckoo Graph Impact
- Deletion does not need tombstones because probe paths are not sequential linear chains. In the Cuckoo bipartite multigraph, deleting a key simply deletes an edge between $T_1[h_1(k)]$ and $T_2[h_2(k)]$, strictly reducing component cycle counts and relaxing graph congestion.
