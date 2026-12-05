An alphametic (cryptarithm) puzzle requires mapping an ordered set of distinct letters one-to-one onto digit values starting from zero (0 through the number of letters minus one) so that a multi-word column addition holds in a given numeral radix. The addition is organized into ordered positional slices from least significant (ones place) to most significant. Within each slice, every letter appears a specified nonnegative integer number of times among the addend words on the left-hand side and a specified number of times in the sum word on the right-hand side.

Each letter must be assigned a unique digit value, and designated leading letters (which appear as the most significant letter of a word) must receive at least the minimum leading digit value so that no word begins with zero. Across positional slices, each slice except the last generates a nonnegative integer carry into the next higher slice: the incoming carry from the preceding slice (zero for the first slice) plus the weighted sum of left-hand-side letter values in that slice must equal the weighted sum of right-hand-side letter values in that slice plus the radix times the outgoing carry (zero for the final slice).

Find a valid one-to-one digit assignment to all letters and valid nonnegative integer carries between slices that minimize the total sum of carries across all inter-slice transitions.

Available input files (paths relative to working directory):
- data/letters.csv — ordered distinct letters in the puzzle. Columns: letter, is_leading (1 if leading letter, 0 otherwise).
- data/slices.csv — ordered positional slices from least significant to most significant. Columns: slice.
- data/lhs_counts.csv — nonzero letter occurrence counts on the left-hand side per slice. Columns: slice, letter, count.
- data/rhs_counts.csv — nonzero letter occurrence counts on the right-hand side per slice. Columns: letter, slice, count.
- data/parameters.csv — scalar parameters. Columns: parameter, value. Contains radix, min_leading_value.
