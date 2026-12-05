Sets
- G: ordered list of wedding guests (data/guests.csv: guest)
- T = {t ⊆ G : 1 ≤ |t| ≤ K, ordered as in G}: all non-empty guest combinations of size up to K (K from data/parameters.csv: max_table_size)

Parameters
- M: maximum number of reception tables allowed (data/parameters.csv: max_tables)
- K: maximum number of guests seated at a single table (data/parameters.csv: max_table_size)
- α(g) ∈ {1, …, 26}: standard English alphabet index of uppercase letter guest g ∈ G
- h_t = |α(first(t)) − α(last(t))|: letter-distance unhappiness penalty of candidate table t ∈ T

Variables
- x_t ∈ {0, 1}, binary: 1 if candidate table combination t is selected, 0 otherwise, ∀ t ∈ T

Objective
- min Σ_{t∈T} h_t · x_t

Constraints
- Maximum number of tables: Σ_{t∈T} x_t ≤ M
- Set partitioning per guest: Σ_{t∈T : g∈t} x_t = 1, ∀ g ∈ G
