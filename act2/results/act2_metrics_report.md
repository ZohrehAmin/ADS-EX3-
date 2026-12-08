# Act II — reproducible metrics report

- Seed: `20260217`; generator: NumPy PCG64.
- Setup: m=1000 bins; load factor α from 0.5 through 2.0 in 0.1 increments; 25 replications for maximum-load summary.
- Search-probe accounting: inspect candidate chains in a fixed order; each lookup adds two hash evaluations.

## F3a — correlated choices

At α=1.0, observed maximum loads: independent d=2: 3; ρ=0.9: 6; identical choices: 7. Correlation erodes the benefit because the second candidate supplies less independent placement information. The identical-choice case behaves like one choice.

## F3b — random choice versus least-loaded choice

At α=1.0, mean maximum load across 25 runs is reported in the JSON/figure. For chaining lookup at α=1, mean successful lookup probe counts (including hash evaluations) were: one-choice 3.452; two candidates, random destination 3.950; least-loaded of two 3.571. Random destination can use randomization to spread keys, but does not exploit load information; the minimum rule does.

## F3c — cost of the second choice

At α=1, the least-loaded two-choice policy uses 3.571 mean successful-search probes versus 3.452 for one-choice under this implementation. This accounting includes the two candidate hash evaluations; it excludes hardware cache misses and wall-clock calibration. At low load, where chains are mostly empty/short, the extra hash computation and candidate memory access may cost more in real time than the saved chain scan.

## Figures

- `../figures/f3_d_choices_balls_bins.png`: maximum load by d with standard-deviation error bars across 25 trials.
- `../figures/f3_overhead_vs_alpha.png`: successful search probe costs across α and placement policy.

## Reproduction

Run `python act2/src/run_act2.py` from the project root. Outputs are deterministic for the fixed seed and NumPy generator. Full metrics are in `act2/results/act2_metrics.json`.
