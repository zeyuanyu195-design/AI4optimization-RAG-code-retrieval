Sets
- N: input strings (data/strings.csv: string)
- M: sequence character positions (data/positions.csv: position)
- A: alphabet symbols (data/alphabet.csv: symbol)
- MA = {(m, a) ∈ M × A : ∃ n ∈ N with x_{n,m} = κ_a}: candidate symbol–position pairs occurring in at least one input string

Parameters
- κ_a: integer code of alphabet symbol a (data/alphabet.csv: code)
- x_{n,m}: integer character code of string n at position m (data/string_characters.csv: code)

Variables
- v_{m,a} ∈ {0, 1}: 1 if symbol a is selected at position m of the center string, ∀ (m, a) ∈ MA
- d ∈ ℝ, continuous: maximum Hamming distance between the center string and any input string

Objective
- min d

Constraints
- One symbol per position: Σ_{a : (m,a) ∈ MA} v_{m,a} = 1, ∀ m ∈ M
- Maximum Hamming distance bound: |M| − Σ_{(m,a) ∈ MA : x_{n,m} = κ_a} v_{m,a} ≤ d, ∀ n ∈ N
