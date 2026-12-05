A workshop produces metal pipes for the automotive industry on three machines that every item visits in the same fixed order (for example bending, then soldering, then assembly). A set of items must be produced; the processing time of every item on every machine is known. Once an operation is started it runs to completion, but an item may wait between machines. Each machine processes only one item at a time, and items may not overtake each other: all machines process the items in one common sequence (a permutation flow shop).

Decide the sequence of the items, i.e. assign each item to exactly one position and each position to exactly one item, together with the start and completion time of the job in each position on each machine, such that:
- the completion time of a position on a machine equals its start time plus the processing time of the item assigned to that position on that machine;
- on each machine, the job in a position cannot start before the job in the previous position has been completed on that machine;
- the job in a position cannot start on a machine before it has been completed on the preceding machine.
Times are non-negative and continuous.

Minimize the makespan, i.e. the completion time of the job in the last position on the last machine.

Available input files (paths relative to working directory):
- data/items.csv — one row per item to be produced (the number of sequence positions equals the number of items). Columns: item.
- data/machines.csv — one row per machine. Columns: machine, stage (1 = first machine visited).
- data/processing_times.csv — one row per machine–item pair. Columns: machine, item, duration.
