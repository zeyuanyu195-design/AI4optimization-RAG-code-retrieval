A chemical process synthesis rule base tests via logical inference whether a target chemical can be synthesized from a known inventory of raw materials and catalysts through a network of candidate elementary reaction rules.

Each chemical species in the system is represented by a binary truth indicator equal to 1 if that chemical can be present/synthesized and 0 otherwise. Chemicals designated as available raw materials or catalysts have their truth indicators fixed to 1, while chemicals designated as unavailable have their truth indicators fixed to 0. Every candidate logical reaction rule associates a rule identifier and a consequent product chemical with a required set of antecedent reactant and catalyst chemicals: whenever all antecedent chemicals required by a rule have indicator 1, the consequent product chemical is logically forced to have indicator 1 as well (equivalently, the sum of negated indicators over the rule's antecedents is at least the negated indicator of its product).

Assign binary truth values to all chemical species consistent with the initial availability fixings and all logical reaction implications so as to minimize the truth indicator of the designated target chemical (a minimum value of 1 proves that the target chemical is logically entailed and therefore synthesizable from the available inputs).

Available input files (paths relative to working directory):
- data/chemicals.csv — chemical species, chemical formula, initial availability flags, and target flag. Columns: chemical, formula, is_available, is_unavailable, is_target.
- data/reaction_rules.csv — logical reaction implication triples linking each reaction rule and consequent product to each required antecedent reactant/catalyst. Columns: reaction, product, reactant.
