Design a collection of custom dice whose faces carry distinct positive integers so that the dice exhibit a balanced non-transitive dominance cycle. Given an ordered list of dice and an ordered list of faces per die, let the total number of faces across all dice be the product of the number of dice and the number of faces per die. Every integer from 1 up to that total number of faces must be assigned to exactly one face across the entire set of dice, so no value is repeated on the same die or across different dice. Within each individual die, face values must be strictly increasing from each face to the next along the face order, and the first face of the first die is fixed to 1.

Each die competes against the next die in cyclic order (each die plays the immediately following die, and the last die plays the first die). When two dice are rolled against each other, every pair of faces is equally likely, and a face on the current die beats a face on the next die whenever its assigned integer is at least 1 greater. Every die in the cycle is required to achieve the exact same total count of winning face pairs against its cyclic successor.

Determine the assignment of unique integer values to all dice faces that maximizes this common number of pairwise face wins per die.

Available input files (paths relative to working directory):
- data/dice.csv — ordered list of dice in the dominance cycle. Columns: die.
- data/faces.csv — ordered list of faces on each die. Columns: face.
