In a two-sided matching problem (stable marriage), an equal number of men and women must be paired into one-to-one marriages. Every woman ranks all men in strict order of preference using positive integers (where rank 1 denotes her most preferred partner and larger ranks denote less preferred partners), and every man similarly ranks all women in strict order of preference (rank 1 being most preferred).

Each woman must be matched with exactly one man, and each man must be matched with exactly one woman. In addition, the matching must be stable: there may be no unmatched man–woman pair (m, w) in which woman w strictly prefers man m to her assigned partner (her assigned partner has a strictly larger numerical rank than m) and simultaneously man m strictly prefers woman w to his assigned partner (his assigned partner has a strictly larger numerical rank than w).

Among all stable one-to-one matchings, find one that minimizes the sum of the women's numerical preference ranks for their assigned partners (the woman-optimal stable matching).

Available input files (paths relative to working directory):
- data/men.csv — men to be matched. Columns: man.
- data/women.csv — women to be matched. Columns: woman.
- data/woman_preferences.csv — each woman's preference rank for each man (smaller rank is more preferred). Columns: woman, man, rank.
- data/man_preferences.csv — each man's preference rank for each woman (smaller rank is more preferred). Columns: man, woman, rank.
