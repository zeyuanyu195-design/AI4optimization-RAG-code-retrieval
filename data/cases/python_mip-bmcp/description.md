A wireless network operator must assign discrete frequency channels to a set of transmitter nodes (cells) in a regional network so as to minimize the total spectrum span used across the network.

Each node requires a specified number of distinct frequency channels. Candidate channels are indexed consecutively starting from zero over a discrete horizon whose cardinality equals the sum of all pairwise and self channel-separation values in the distance table plus the sum of required channels across all nodes.

To prevent co-channel and adjacent-channel electromagnetic interference, channel assignments must obey two types of pairwise conflict constraints derived from a directed node-pair separation table:
- Inter-node separation: for any two distinct ordered nodes (i, j), if channel c1 is assigned to node i and channel c2 with c1 <= c2 < c1 + d(i, j) is considered for node j, at most one of those two assignments may be selected.
- Intra-node separation: within any single node i, if two channels c1 and c2 satisfy c1 < c2 < c1 + d(i, i), at most one of them may be assigned to node i.

The spectrum span z is a nonnegative continuous value bounded below by (c + 1) whenever channel index c is assigned to any node. Determine the binary channel assignments for every node that satisfy all channel demands and separation rules while minimizing the spectrum span z.

Available input files:
- data/nodes.csv — transmitter nodes and channel demand per node. Columns: node, required_channels.
- data/channel_distances.csv — minimum channel separation distances for ordered node pairs (including diagonal intra-node entries node_i = node_j). Columns: node_i, node_j, min_distance.
