A raw-material cutting planner packs a set of rectangular items without rotation onto horizontal shelves (levels) cut across a vertical strip of fixed raw-material width so as to minimize the total height of all opened levels.

Each rectangular item has a given positive width and height. Under two-dimensional level packing, each opened level is initialized by a representative tallest item whose height defines the vertical height of that level; any other item packed into the same level must have height less than or equal to the level-defining item's height.

Every item must either open and represent its own level or be assigned to the level opened by another item of greater or equal height. When an item opens a level, the total width of all other items assigned to that level cannot exceed the remaining horizontal strip width (`strip_width` minus the level-defining item's width); if an item does not open a level, no other items may be assigned to it.

Determine which items open horizontal levels and how remaining items are grouped into those levels to minimize total strip height.

Available input files:
- data/items.csv — rectangular items to pack with fixed orientation. Columns: item, width, height.
- data/parameters.csv — scalar strip parameter. Columns: parameter, value. Contains strip_width.
