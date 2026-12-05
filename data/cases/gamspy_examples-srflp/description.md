A manufacturing engineer places an ordered set of machines of given lengths side by side without overlap along a single straight corridor to minimize total daily material-handling cost.

Let the corridor span from coordinate zero up to the total length equal to the sum of all machine lengths. Each machine's center position must lie at least half its own length from zero and at most total corridor length minus half its own length, ensuring every machine stays completely inside the corridor.

For every unordered pair of distinct machines (indexed by ordered pairs where the first machine precedes the second in the input machine list), the center-to-center distance equals the exact absolute value of the difference between their center coordinates, selected via a binary relative-order decision so one machine lies either completely to the left or completely to the right of the other. Non-overlap requires this center-to-center distance to be at least half the sum of the two machines' lengths.

Daily material transports between machines incur cost equal to the combined directed daily transport flow in both directions between the two machines (treating unlisted directed pairs as zero) multiplied by their center-to-center distance. Determine the machine center positions that minimize total daily material-handling cost.

Available input files:
- data/machines.csv — ordered list of machines and their corridor lengths in meters. Columns: machine, length.
- data/flows.csv — daily material transport quantities between ordered pairs of machines. Columns: machine_1, machine_2, flow.
