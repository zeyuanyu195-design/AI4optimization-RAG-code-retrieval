def build_model():
    data = read_json("data/instance.json")
    n = int(data["num_nodes"])
    F = float(data["bisection_capacity_F"])
    f = [float(v) for v in data["node_weights"]]

    w = {}
    for (u, v), ew in zip(data["edges"], data["edge_weights"]):
        a, b = (int(u), int(v)) if int(u) < int(v) else (int(v), int(u))
        w[a, b] = float(ew)
    for j in range(1, n):
        if (0, j) not in w:
            w[0, j] = 0.0

    E = sorted(w.keys())
    adj = {v: [] for v in range(n)}
    for a, b in E:
        adj[a].append(b)
        adj[b].append(a)
    nbr = {v: set(adj[v]) for v in range(n)}

    y = {(a, b): f"y[{a},{b}]" for a, b in E}
    variables = [{"name": y[a, b], "type": "binary", "lb": 0, "ub": 1} for a, b in E]
    obj = {y[a, b]: w[a, b] for a, b in E if w[a, b] != 0.0}

    rows = [
        ({y[0, j]: f[j] for j in range(1, n)}, "<=", F),
        ({y[0, j]: -f[j] for j in range(1, n)}, "<=", F - sum(f)),
    ]
    for a, b in E:
        for c in sorted(nbr[a] & nbr[b]):
            if c > b:
                yab, yac, ybc = y[a, b], y[a, c], y[b, c]
                rows.append(({yab: 1.0, yac: -1.0, ybc: -1.0}, "<=", 0.0))
                rows.append(({yac: 1.0, yab: -1.0, ybc: -1.0}, "<=", 0.0))
                rows.append(({ybc: 1.0, yab: -1.0, yac: -1.0}, "<=", 0.0))
                rows.append(({yab: 1.0, yac: 1.0, ybc: 1.0}, "<=", 2.0))

    constraints = [{"name": f"c{k}", "coefficients": co, "sense": s, "rhs": rhs} for k, (co, s, rhs) in enumerate(rows)]
    return {"variables": variables, "objective": {"sense": "min", "coefficients": obj, "constant": 0.0}, "constraints": constraints}
