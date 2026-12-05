A set of scattered objects located at known coordinates in a two-dimensional plane must be stored in an ordered row of boxes aligned from left to right along a line. Each box has known planar coordinates, and the displacement cost of storing an object in a box is measured by the squared Euclidean distance between the object's position and the box's position.

Every box must hold exactly one object, and every object must be placed in exactly one box. In addition, pairs of objects are subject to relative placement rules along the left-to-right sequence of boxes:
- For each `immediate_left` pair `(first_object, second_object)`, `first_object` must be placed in the box immediately to the left of the box assigned to `second_object` (so `second_object` cannot occupy the leftmost box).
- For each `adjacent` pair `(first_object, second_object)`, whenever `first_object` is assigned to a box, `second_object` must be assigned to an immediately neighboring box (either immediately to the left or immediately to the right, respecting the two end boxes of the row).

Determine the assignment of objects to boxes that satisfies all one-to-one assignment and relative placement rules while minimizing the total squared Euclidean displacement across all objects.

Available input files:
- `data/boxes.csv` — ordered left-to-right list of storage boxes. Columns: `box_id`, `x`, `y`.
- `data/objects.csv` — objects to store and their planar coordinates. Columns: `object_id`, `x`, `y`.
- `data/placement_rules.csv` — pairwise relative placement rules. Columns: `rule_type` (`immediate_left` or `adjacent`), `first_object`, `second_object`.
