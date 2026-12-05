A single vehicle stationed at `depot` in a network of `n` cities (`V = {1, ..., n}`) selects a subset of cities to visit along a single simple closed tour (the Orienteering Problem, `OP`). Each city `v in V` offers a nonnegative prize `p_v` (`0` at `depot`), and each undirected link `e = (i, j) in E` (`i < j`) has a symmetric nonnegative travel time `t_e`.

The tour must include `depot`, traverse edges whose total travel time does not exceed the time budget `t0`, and form one connected simple cycle passing through `depot`. Every visited city has degree `2` in the selected edge set, every unvisited city has degree `0`, no edge incident to an unvisited city may be used, and every visited non-depot city must be connected to `depot` along active tour edges (enforced via single-commodity connectivity flow from `depot` over the bidirected orientation of selected edges so that disconnected subtours are excluded).

Maximize the total prize collected over all visited cities.

Available input files:
- `data/instance.json`: `n` (number of cities), `depot` (1-based depot ID), `t0` (maximum total travel time), `prizes` (mapping string node ID `"v"` to prize `p_v`), and `travel_times` (mapping string pair `"(i,j)"` with `i < j` to edge travel time `t_{i,j}`).
