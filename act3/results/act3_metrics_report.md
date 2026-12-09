# Act III — Reproducible Metrics Report: Redistribution (Robin Hood Hashing)

- **Seed:** `20260217`
- **Generator:** NumPy PCG64
- **Parameters:** Table size $m = 1000$, $\alpha \in [0.2, 0.9]$, 30 replications per $\alpha$.

## 1. Mandatory Failure F4a — Naive Deletion & Repairs

- **Minimal Key Sequence:** 3 keys (`K1`, `K2`, `K3`) with identical home slot 0 in table size $m=5$.
- **Naive Deletion of K2:** Resulted in `K3 found = False` (False Negative, stopped after 2 probes at the empty slot).
- **Repair 1 (Tombstone):** `K3 found = True` in 3 probes (Preserves cluster continuity invariant).
- **Repair 2 (Backward Shift):** `K3 found = True` in 2 probes (Preserves Robin Hood sorted-displacement invariant without tombstones).

## 2. Mandatory Failure F4b — Invariant Violation & Early Termination

- **Invariant Broken:** Ordinary insertion ordering used without Robin Hood displacement stealing.
- **Outcome:** Target key `C` was located at slot 2, but early termination triggered prematurely after 2 probe(s).
- **False Negative Verified:** `True`.

## 3. Performance Comparison: Robin Hood vs Ordinary Linear Probing

| $\alpha$ | RH Mean | OLP Mean | RH Var | OLP Var | RH Max | OLP Max | RH Unsucc | OLP Unsucc |
|:---:|:---:|:---:|:---:|:---:|:---:|:---:|:---:|:---:|
| 0.20 | 1.117 | 1.117 | 0.125 | 0.158 | 2.8 | 3.7 | 1.237 | 1.292 |
| 0.40 | 1.346 | 1.346 | 0.416 | 0.757 | 4.5 | 8.0 | 1.520 | 1.864 |
| 0.60 | 1.763 | 1.763 | 1.152 | 3.455 | 6.5 | 18.5 | 2.095 | 3.656 |
| 0.70 | 2.142 | 2.142 | 2.006 | 8.298 | 8.2 | 28.8 | 2.515 | 5.881 |
| 0.80 | 2.978 | 2.978 | 5.168 | 31.133 | 11.8 | 59.5 | 3.387 | 12.659 |
| 0.85 | 3.609 | 3.609 | 7.523 | 66.468 | 13.7 | 90.0 | 4.056 | 20.488 |
| 0.90 | 5.332 | 5.332 | 17.804 | 220.302 | 17.6 | 160.8 | 5.809 | 42.941 |
