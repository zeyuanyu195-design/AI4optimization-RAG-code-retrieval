Sets
- S: ordered stations with 1-based index ord(s) (stations.csv: station); LL = {(u,v) ∈ S×S : ord(u) < ord(v)}
- E ⊆ S×S: track entries (edges.csv: from_station, to_station); D = {(a,b) ∈ S×S : (a,b) ∈ E ∨ (b,a) ∈ E}
- LF: ordered frequency levels with 1-based multiplier φ_f = ord(f) (frequencies.csv: frequency)
- L = {(u,v,s_1,s_2) ∈ LL×E : {s_1,s_2} lies on the unique shortest (D, w)-path between u and v}

Parameters
- tt_s (stations.csv: turnaround_time); rt_{s_1,s_2}, lfr_{s_1,s_2} (edges.csv: running_time, min_frequency); od_{u,v} (demands.csv: passengers)
- m_0 = mincars, A = max_add_cars, ccap, cfx, crm, trm, mph = minutes_per_hour, F_max = max_edge_freq (parameters.csv)
- w_{a,b} = max(rt_{a,b}, rt_{b,a}) for (a,b) ∈ D; maxtcap = (m_0 + A)·ccap
- load_{s_1,s_2} = Σ_{(u,v):(u,v,s_1,s_2)∈L} od_{u,v}, f^lo_{s_1,s_2} = max(lfr_{s_1,s_2}, ⌈load_{s_1,s_2}/maxtcap⌉), req_{s_1,s_2} = ⌈load_{s_1,s_2}/ccap⌉, ∀ (s_1,s_2) ∈ E
- len_{u,v} = Σ_{(s_1,s_2):(u,v,s_1,s_2)∈L} rt_{s_1,s_2}, σ_{u,v} = (len_{u,v} + tt_u + tt_v)/mph, ∀ (u,v) ∈ LL
- xc_{u,v,f} = φ_f·len_{u,v}(trm + m_0·crm) + m_0·⌈σ_{u,v}·φ_f⌉·cfx, yc_{u,v,f} = φ_f·len_{u,v}·crm + ⌈σ_{u,v}·φ_f⌉·cfx, ∀ (u,v) ∈ LL, f ∈ LF

Variables
- x_{u,v,f} ∈ {0,1}: 1 if line (u,v) runs at frequency level f, ∀ (u,v) ∈ LL, f ∈ LF
- y_{u,v,f} ∈ {0,…,A} integer: additional cars per train on line (u,v) at frequency level f, ∀ (u,v) ∈ LL, f ∈ LF
- freq_{s_1,s_2} ∈ [f^lo_{s_1,s_2}, F_max], continuous: total train frequency on entry (s_1,s_2), ∀ (s_1,s_2) ∈ E

Objective
- min Σ_{(u,v)∈LL} Σ_{f∈LF} (xc_{u,v,f} · x_{u,v,f} + yc_{u,v,f} · y_{u,v,f})

Constraints
- Entry frequency: freq_{s_1,s_2} − Σ_{(u,v):(u,v,s_1,s_2)∈L} Σ_{f∈LF} φ_f · x_{u,v,f} = 0, ∀ (s_1,s_2) ∈ E
- Passenger capacity: Σ_{(u,v):(u,v,s_1,s_2)∈L} Σ_{f∈LF} φ_f (m_0 · x_{u,v,f} + y_{u,v,f}) ≥ req_{s_1,s_2}, ∀ (s_1,s_2) ∈ E
- Single frequency per line: Σ_{f∈LF} x_{u,v,f} ≤ 1, ∀ (u,v) ∈ LL
- Car coupling: y_{u,v,f} − A · x_{u,v,f} ≤ 0, ∀ (u,v) ∈ LL, f ∈ LF
