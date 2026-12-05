Sets
- B: candidate excavation blocks (data/blocks.csv: block)
- A ⊆ B × B: directed slope-precedence pairs (b, b') where b' lies directly above b (data/arcs.csv: block, above_block)

Parameters
- p_b: net profit (or loss) in USD from extracting block b (blocks.csv: profit)

Variables
- 0 ≤ extract_b ≤ 1, continuous: extraction level of block b (totally unimodular relaxation of binary selection), ∀ b ∈ B

Objective
- max Σ_{b∈B} p_b · extract_b

Constraints
- Slope precedence: extract_b ≤ extract_{b'}, ∀ (b, b') ∈ A
