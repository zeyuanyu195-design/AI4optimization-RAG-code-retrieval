def build_model():
    d = read_json("data/instance.json")
    n = int(d["graph"]["num_vertices"])
    edges = [(int(i), int(j)) for i, j in d["graph"]["edges"]]
    clusters = [[int(i) for i in c] for c in d["partition"]["clusters"]]
    P = int(d["partition"]["num_clusters"])
    y = [f"y_{k}" for k in range(P)]
    w = {(i, k): f"w_{i}_{k}" for i in range(n) for k in range(P)}
    V = [{"name": nm, "type": "binary", "lb": 0, "ub": 1} for nm in (*y, *w.values())]
    obj = {y[k]: 1.0 for k in range(P)}
    rows = []
    for i in range(n):
        for k in range(P):
            rows.append(({w[i, k]: 1.0, y[k]: -1.0}, "<=", 0.0))
    for i, j in edges:
        for k in range(P):
            rows.append(({w[i, k]: 1.0, w[j, k]: 1.0}, "<=", 1.0))
    for cl in clusters:
        rows.append(({w[i, k]: 1.0 for i in cl for k in range(P)}, "=", 1.0))
    for k in range(1, P):
        rows.append(({y[k]: 1.0, y[k - 1]: -1.0}, "<=", 0.0))
    return {
        "variables": V,
        "objective": {"sense": "min", "coefficients": obj, "constant": 0.0},
        "constraints": [{"name": f"c{r}", "coefficients": co, "sense": s, "rhs": b} for r, (co, s, b) in enumerate(rows)],
    }
