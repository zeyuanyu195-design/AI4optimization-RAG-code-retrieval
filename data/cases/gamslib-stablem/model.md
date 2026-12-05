Sets
- M: men (data/men.csv: man)
- W: women (data/women.csv: woman)

Parameters
- wp_{w,m}: preference rank assigned by woman w to man m, smaller is better (data/woman_preferences.csv: rank)
- mp_{m,w}: preference rank assigned by man m to woman w, smaller is better (data/man_preferences.csv: rank)

Variables
- x_{w,m} ∈ {0, 1}: 1 if woman w is matched with man m, ∀ w ∈ W, m ∈ M

Objective
- min Σ_{w∈W} Σ_{m∈M} wp_{w,m} · x_{w,m}

Constraints
- One partner per woman: Σ_{m∈M} x_{w,m} = 1, ∀ w ∈ W
- One partner per man: Σ_{w∈W} x_{w,m} = 1, ∀ m ∈ M
- Stability (no blocking pair): Σ_{m'∈M : wp_{w,m'} > wp_{w,m}} x_{w,m'} + Σ_{w'∈W : mp_{m,w'} > mp_{m,w}} x_{w',m} ≤ 1, ∀ w ∈ W, m ∈ M
