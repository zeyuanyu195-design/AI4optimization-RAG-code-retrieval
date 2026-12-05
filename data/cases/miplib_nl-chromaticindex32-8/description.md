A computing center is deploying an interconnection network across `n` server clusters indexed `0..n-1` (corresponding to clusters `1..n`), where each cluster contains `12` processing units labeled `0..11` (global vertex ID `12*k + u` for local unit `u` in cluster `k`). Differences in unit cooling methods and cable installation costs per meter do not affect channel assignment rules.

Within every cluster `k`:
- A primary 7-unit loop connects local units `0-1-2-3-4-5-6-0`.
- A secondary 5-unit loop connects local units `7-9-11-8-10-7`.
- Internal bridge links connect local pairs `(0, 7)`, `(2, 8)`, `(5, 10)`, and `(6, 11)`.
- In prototype cluster `k = 0`, an additional internal bridge connects `(4, 9)`; in every standard cluster `k >= 1`, that bridge instead connects `(3, 9)`.

Across clusters, for every `k >= 1`, an inter-cluster trunk link connects local unit `4` of cluster `k` to local unit `1` of cluster `k - 1`.

Every undirected network link in this simple graph must be assigned a communication channel (color) such that no two links incident to the same processing unit share the same channel. Because the constructed graph has maximum vertex degree `Delta = 3`, Vizing's theorem guarantees an upper bound of `Delta + 1` candidate channels. Determine an edge-channel assignment that minimizes the total number of distinct channels used across the network.

Available input files:
- `data/parameters.csv` — scalar parameter table with columns `parameter, value` containing `n` (number of 12-unit server clusters).
