Design an ordered cycle of custom dice, each having an ordered set of faces, so that every die beats the next die in cyclic order (and the last die beats the first die) on as many face-to-face outcomes as possible. Each face of each die is assigned a real value bounded between a given lowest face value and a derived highest face value equal to the number of dice times the number of faces per die, with the first face of the first die fixed to the lowest face value. On each individual die, consecutive faces in the ordered face list must increase by at least 1 from each face to the next; values may be shared across different dice.

Each die competes against its cyclic successor across all pairs of faces (one face from the current die and one face from the next die). Binary pairwise win indicators record whether face f of die d exceeds face f' of its cyclic successor by at least 1, enforced via a big-M dominance constraint with constant equal to the highest face value minus the lowest face value plus 1. All dice in the cycle are required to achieve the exact same total count of winning face pairs against their respective cyclic successors.

Choose the face values and binary win indicators to maximize the common number of pairwise face wins per die.

Available input files (paths relative to working directory):
- data/dice.csv — ordered list of dice in the cyclic tournament. Columns: die.
- data/faces.csv — ordered list of faces on each die. Columns: face.
- data/parameters.csv — scalar parameters. Columns: parameter, value. Contains lowest_face_value.
