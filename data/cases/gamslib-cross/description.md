A farmer must ferry a collection of items from the near bank to the far bank of a river across an ordered sequence of discrete time periods. At the initial period, all items start on the near bank, and the farmer alternates banks between consecutive periods: in odd-numbered periods (1st, 3rd, …) the trip goes from the near bank to the far bank (direction +1), and in even-numbered periods (2nd, 4th, …) the return trip goes from the far bank to the near bank (direction −1), until all items reach the far bank.

During each transition between consecutive periods, the boat carries the farmer together with at most a specified item capacity of possessions along that period's crossing direction (or the farmer may cross empty-handed, or stop crossing once all items have reached the far bank). Certain pairs of items are mutually incompatible and cannot be left unattended together on the bank opposite the farmer unless every item has already arrived on the far bank: specifically, in any period prior to completion, the two items of an incompatible pair cannot both reside on the near bank when the farmer is about to depart from the near bank without taking at least one of them, nor both reside on the unvisited bank while the farmer is on the other side, modeled via the signed directional safety inequality against the completion indicator.

At each period, a nonnegative completion indicator cannot exceed the far-bank presence indicator of any item, so it can reach 1 only when every item is on the far bank. Plan the item locations and river crossings across the horizon to maximize the sum of completion indicators over all time periods (equivalently completing the crossing as early as possible and remaining done thereafter).

Available input files (paths relative to working directory):
- data/items.csv — items to transport across the river. Columns: item.
- data/periods.csv — ordered discrete time periods. Columns: period.
- data/incompatible_pairs.csv — pairs of items that cannot be left alone together without the farmer. Columns: item1, item2.
- data/parameters.csv — scalar parameters. Columns: parameter, value. Contains boat_item_capacity.
