# Act 1: Empirical Instrumentation & Simulation Report

## Act 1 - Experiment F1: Scale vs Lookup Cost & Extreme Structures

Fixed load factor $\alpha = 0.5$ ($m = 2n$)

| n | Chaining Mean Probe | Chaining Max Probe | Longest Chain | Linear Mean Probe | Linear Max Probe | Longest Cluster |
|---|---|---|---|---|---|---|
| 1000 | 1.2450 | 4 | 4 | 1.5330 | 11 | 16 |
| 5000 | 1.2580 | 5 | 5 | 1.4990 | 16 | 23 |
| 10000 | 1.2458 | 5 | 5 | 1.4849 | 22 | 24 |
| 20000 | 1.2490 | 5 | 5 | 1.4972 | 26 | 33 |
| 50000 | 1.2471 | 6 | 6 | 1.4979 | 26 | 44 |
| 100000 | 1.2505 | 6 | 6 | 1.4980 | 41 | 53 |
| 200000 | 1.2526 | 6 | 6 | 1.5053 | 30 | 43 |
| 500000 | 1.2500 | 6 | 6 | 1.5004 | 38 | 40 |
| 1000000 | 1.2493 | 8 | 8 | 1.4969 | 35 | 46 |


## Act 1 - Experiment F2: Critical Slowdown as $\alpha \to 1$

Fixed $n = 10000$

| Load Factor ($\alpha$) | Table Size ($m$) | Linear Mean Probe | Linear Max Probe | Longest Cluster |
|---|---|---|---|---|
| 0.50 | 20000 | 1.5059 | 23 | 28 |
| 0.60 | 16666 | 1.7275 | 29 | 43 |
| 0.70 | 14285 | 2.0943 | 59 | 92 |
| 0.80 | 12500 | 3.0087 | 171 | 192 |
| 0.85 | 11764 | 4.0328 | 195 | 271 |
| 0.90 | 11111 | 5.7705 | 394 | 462 |
| 0.95 | 10526 | 9.4017 | 1106 | 1266 |
| 0.98 | 10204 | 21.6693 | 1908 | 2488 |

