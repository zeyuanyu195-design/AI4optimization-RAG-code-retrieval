def build_model():
    d = read_json("data/instance.json")
    n = int(d["problem_size"]["n"])
    vals = d["distance_matrix_upper_triangular"]["values"]
    clusters, cof = {}, {}
    for c in d["clusters"]:
        cid = int(c["id"])
        cnodes = [int(v) for v in c["node_ids"]]
        clusters[cid] = cnodes
        for v in cnodes:
            cof[v] = cid
    cids = list(clusters.keys())
    m = len(cids)
    edges, costs, dv, dc = [], [], [[] for _ in range(n)], {cid: [] for cid in cids}
    for i in range(n):
        for j in range(i + 1, n):
            if cof[i] != cof[j]:
                e = len(edges)
                edges.append((i, j))
                costs.append(float(vals[i * (2 * n - i - 1) // 2 + (j - i - 1)]))
                dv[i].append(e)
                dv[j].append(e)
                dc[cof[i]].append(e)
                dc[cof[j]].append(e)
    ne = len(edges)
    x = [f"x_{e}" for e in range(ne)]
    y = [f"y_{v}" for v in range(n)]
    V = [{"name": nm, "type": "binary", "lb": 0, "ub": 1} for nm in (*x, *y)]
    obj = {x[e]: costs[e] for e in range(ne)}
    rows = []
    for v in range(n):
        rows.append(({**{x[e]: 1.0 for e in dv[v]}, y[v]: -2.0}, "=", 0.0))
    for cid in cids:
        cset = set(clusters[cid])
        rows.append(({y[v]: 1.0 for v in clusters[cid]}, "=", 1.0))
        rows.append(({x[e]: 1.0 for e in dc[cid]}, "=", 2.0))
        for w in range(n):
            if w not in cset:
                fan = [e for e in dv[w] if cof[edges[e][1] if edges[e][0] == w else edges[e][0]] == cid]
                if fan:
                    rows.append(({**{x[e]: 1.0 for e in fan}, y[w]: -1.0}, "<=", 0.0))
    for mask in range(1, 1 << (m - 1)):
        uch = {cids[0], *[cids[b + 1] for b in range(m - 1) if (mask >> b) & 1]}
        if 2 <= len(uch) <= m - 2:
            cut = {x[e]: 1.0 for e, (i, j) in enumerate(edges) if (cof[i] in uch) != (cof[j] in uch)}
            rows.append((cut, ">=", 2.0))
    return {
        "variables": V,
        "objective": {"sense": "min", "coefficients": obj, "constant": 0.0},
        "constraints": [{"name": f"c{k}", "coefficients": co, "sense": s, "rhs": b} for k, (co, s, b) in enumerate(rows)],
    }
