def build_model():
    d = read_json("data/instance.json")
    n, depot, t0 = int(d["n"]), int(d["depot"]), float(d["t0"])
    V = list(range(1, n + 1))
    pr = {int(k): float(v) for k, v in d["prizes"].items()}
    tr = {}
    for ks, cost in d["travel_times"].items():
        a, b = parse_literal(ks)
        tr[min(int(a), int(b)), max(int(a), int(b))] = float(cost)
    E = sorted(tr.keys())
    dv, nb = {v: [] for v in V}, {v: [] for v in V}
    for i, j in E:
        dv[i].append((i, j))
        dv[j].append((i, j))
        nb[i].append(j)
        nb[j].append(i)
    x = {e: f"x_{e[0]}_{e[1]}" for e in E}
    y = {v: f"y_{v}" for v in V}
    f = {}
    for i, j in E:
        f[i, j] = f"f_{i}_{j}"
        f[j, i] = f"f_{j}_{i}"
    M = float(n - 1)
    vars_ = [{"name": nm, "type": "binary", "lb": 0, "ub": 1} for nm in (*x.values(), *y.values())]
    vars_ += [{"name": nm, "type": "continuous", "lb": 0, "ub": M} for nm in f.values()]
    obj = {y[v]: pr[v] for v in V}
    rows = [({x[e]: tr[e] for e in E}, "<=", t0), ({y[depot]: 1.0}, "=", 1.0)]
    for v in V:
        rows.append(({**{x[e]: 1.0 for e in dv[v]}, y[v]: -2.0}, "=", 0.0))
        if v != depot:
            for e in dv[v]:
                rows.append(({x[e]: 1.0, y[v]: -1.0}, "<=", 0.0))
            co = {y[v]: -1.0}
            for u in nb[v]:
                co[f[u, v]] = 1.0
                co[f[v, u]] = -1.0
            rows.append((co, "=", 0.0))
    for i, j in E:
        rows.append(({f[i, j]: 1.0, f[j, i]: 1.0, x[i, j]: -M}, "<=", 0.0))
    return {
        "variables": vars_,
        "objective": {"sense": "max", "coefficients": obj, "constant": 0.0},
        "constraints": [{"name": f"c{k}", "coefficients": co, "sense": s, "rhs": b} for k, (co, s, b) in enumerate(rows)],
    }
