Sets
- P: ports (data/ports.csv: port)
- V: candidate voyages (data/voyages.csv: voyage)
- K: ship classes (data/ship_classes.csv: ship_class)
- KP ⊆ K × P: compatible (ship_class, port) docking pairs (data/port_capability.csv: ship_class, port)
- VP ⊆ V × P: (voyage, port) visit pairs (data/voyage_ports.csv: voyage, port)
- VK = {(v, k) ∈ V × K : ∀ p ∈ P with (v, p) ∈ VP, (k, p) ∈ KP}: feasible (voyage, ship_class) pairs (derived)
- VKP = {(v, k, p) ∈ VK × P : (v, p) ∈ VP}: feasible (voyage, ship_class, port) pickup triples (derived)

Parameters
- d_p: recruits needing transport at port p (ports.csv: men_needing_transport)
- shipcap_k: passenger capacity of ship class k in men (ship_classes.csv: ship_capacity)
- n_k: number of available ships of class k (ship_classes.csv: ships_available)
- dist_v: round-trip distance of voyage v (voyages.csv: distance)
- w_1, w_2, w_3: weights on total voyages, ship-miles, and man-miles (parameters.csv: w1_voyage_weight, w2_ship_miles_weight, w3_man_miles_weight)

Variables
- z_vk ∈ {0, …, n_k}, integer: number of times voyage v is sailed by ship class k, ∀ (v, k) ∈ VK
- y_vkp ≥ 0, continuous: number of men transported from port p via voyage v and ship class k, ∀ (v, k, p) ∈ VKP
- voyages free, continuous: total number of voyages sailed
- shipmiles free, continuous: total ship-miles traveled
- manmiles free, continuous: total personnel-miles traveled

Objective
- min w_1 · voyages + w_2 · shipmiles + w_3 · manmiles

Constraints
- Port pickup demand: Σ_{(v,k):(v,k,p)∈VKP} y_vkp ≥ d_p, ∀ p ∈ P
- Voyage capacity: Σ_{p:(v,k,p)∈VKP} y_vkp − shipcap_k · z_vk ≤ 0, ∀ (v, k) ∈ VK
- Fleet availability: Σ_{v:(v,k)∈VK} z_vk ≤ n_k, ∀ k ∈ K
- Voyages definition: voyages − Σ_{(v,k)∈VK} z_vk = 0
- Ship-miles definition: shipmiles − Σ_{(v,k)∈VK} dist_v · z_vk = 0
- Man-miles definition: manmiles − Σ_{(v,k,p)∈VKP} dist_v · y_vkp = 0
