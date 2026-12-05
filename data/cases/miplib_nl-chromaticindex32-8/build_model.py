def build_model():
    params = {r["parameter"]: int(round(float(r["value"]))) for r in read_csv("data/parameters.csv")}
    n = params["n"]

    raw_edges = []
    c7 = [0, 1, 2, 3, 4, 5, 6]
    c5 = [7, 9, 11, 8, 10]
    common = [(0, 7), (2, 8), (5, 10), (6, 11)]

    for k in range(n):
        base = 12 * k
        for i in range(len(c7)):
            a, b = base + c7[i], base + c7[(i + 1) % len(c7)]
            raw_edges.append((a, b) if a < b else (b, a))
        for i in range(len(c5)):
            a, b = base + c5[i], base + c5[(i + 1) % len(c5)]
            raw_edges.append((a, b) if a < b else (b, a))
        for ul, vl in common:
            a, b = base + ul, base + vl
            raw_edges.append((a, b) if a < b else (b, a))
        a, b = (base + 4, base + 9) if k == 0 else (base + 3, base + 9)
        raw_edges.append((a, b) if a < b else (b, a))
        if k > 0:
            a, b = base + 4, 12 * (k - 1) + 1
            raw_edges.append((a, b) if a < b else (b, a))

    edges = sorted(set(raw_edges))
    adj = {}
    for e in edges:
        u_node, v_node = e
        if u_node not in adj:
            adj[u_node] = []
        if v_node not in adj:
            adj[v_node] = []
        adj[u_node].append(e)
        adj[v_node].append(e)

    max_deg = max(len(adj[v]) for v in adj)
    colors = list(range(max_deg + 1))

    x = {(e, c): f"x_{e}_{c}" for e in edges for c in colors}
    u = {c: f"u_{c}" for c in colors}

    variables = [{"name": x[e, c], "type": "binary", "lb": 0, "ub": 1} for e in edges for c in colors]
    variables += [{"name": u[c], "type": "binary", "lb": 0, "ub": 1} for c in colors]

    objective = {"sense": "min", "coefficients": {u[c]: 1.0 for c in colors}, "constant": 0}

    constraints = []
    for e in edges:
        constraints.append({"name": f"edge_color_{e}", "coefficients": {x[e, c]: 1.0 for c in colors}, "sense": "=", "rhs": 1.0})
    for v in adj:
        for c in colors:
            co = {x[e, c]: 1.0 for e in adj[v]}
            co[u[c]] = -1.0
            constraints.append({"name": f"vertex_{v}_color_{c}", "coefficients": co, "sense": "<=", "rhs": 0.0})

    return {"variables": variables, "objective": objective, "constraints": constraints}
