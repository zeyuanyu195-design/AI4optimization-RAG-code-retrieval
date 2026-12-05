def build_model():
    data = read_json("data/instance.json")
    ni, nt = int(data["num_items"]), int(data["num_periods"])
    I, T = list(range(ni)), list(range(nt))
    d = [[float(v) for v in row] for row in data["demand"]]
    sc = [float(v) for v in data["setup_cost"]]
    hc = [float(v) for v in data["holding_cost"]]
    vc = [float(v) for v in data["variable_cost"]]
    st = [float(v) for v in data["setup_time"]]
    vt = [float(v) for v in data["variable_time"]]
    fc = [float(v) for v in data["initial_inventory_cost"]]
    cap = [float(v) for v in data["capacity"]]

    x = {(i, t): f"x[{i},{t}]" for i in I for t in T}
    y = {(i, t): f"y[{i},{t}]" for i in I for t in T}
    s = {(i, t): f"s[{i},{t}]" for i in I for t in range(-1, nt)}

    variables = [{"name": x[i, t], "type": "continuous", "lb": 0, "ub": None} for i in I for t in T]
    variables += [{"name": y[i, t], "type": "binary", "lb": 0, "ub": 1} for i in I for t in T]
    variables += [{"name": s[i, t], "type": "continuous", "lb": 0, "ub": None} for i in I for t in range(-1, nt)]

    obj = {s[i, -1]: fc[i] for i in I}
    for i in I:
        for t in T:
            obj[y[i, t]] = sc[i]
            obj[x[i, t]] = vc[i]
            obj[s[i, t]] = hc[i]

    rows = []
    for i in I:
        for t in T:
            rows.append(({s[i, t - 1]: 1.0, x[i, t]: 1.0, s[i, t]: -1.0}, "=", d[i][t]))
    for t in T:
        co = {}
        for i in I:
            co[y[i, t]] = st[i]
            co[x[i, t]] = vt[i]
        rows.append((co, "<=", cap[t]))
    for i in I:
        for t in T:
            sd = sum(d[i][u] for u in range(t, nt))
            ub = min((cap[t] - st[i]) / vt[i], sd) if vt[i] > 0.0 else sd
            ub = max(ub, 0.0)
            rows.append(({x[i, t]: 1.0, y[i, t]: -ub}, "<=", 0.0))
    for i in I:
        rows.append(({s[i, nt - 1]: 1.0}, "=", 0.0))

    constraints = [{"name": f"c{k}", "coefficients": co, "sense": sn, "rhs": b} for k, (co, sn, b) in enumerate(rows)]
    return {"variables": variables, "objective": {"sense": "min", "coefficients": obj, "constant": 0.0}, "constraints": constraints}
