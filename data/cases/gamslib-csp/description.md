In computational biology and coding theory, the closest-string problem seeks a consensus or center sequence over a finite alphabet that is as close as possible to a given collection of equal-length input strings. Each input string assigns an integer-coded alphabet symbol to every character position along the sequence. At each position, the center string selects exactly one candidate alphabet symbol from the symbols that appear at that position in at least one input string.

The Hamming distance between the center string and an input string equals the total sequence length minus the number of character positions at which the selected center symbol matches the input string's symbol. Determine which candidate symbol to select at each character position so as to minimize the maximum Hamming distance between the center string and all given input strings.

Available input files (paths relative to working directory):
- data/strings.csv — input string identifiers. Columns: string.
- data/positions.csv — sequence character positions. Columns: position.
- data/alphabet.csv — alphabet symbols and their integer codes. Columns: symbol, code.
- data/string_characters.csv — character code of each input string at each sequence position. Columns: string, position, code.
