def build_model():
    d = read_json("data/instance.json")
    nV, dep = int(d["num_nodes"]), int(d["depot"])
    V = list(range(nV))
    cost = {(int(a[0]), int(a[1])): float(a[2]) for a in d["arcs"]}
    A = list(cost.keys())
    prof = {(int(a[0]), int(a[1])): float(a[2]) for a in d["profitable_arcs"]}
    R = list(prof.keys())
    M = float(len(R))

    E1 = [(int(e[0]), int(e[1])) for e in d["strong_incompatibilities"]]
    val = {i: 0.0 for i in V}
    for (i, j), p in prof.items():
        val[i] += p - cost.get((i, j), 0.0)
    gamma = float(d.get("generation_parameters", {}).get("gamma", 0.01))
    E2, wpen = [], {}
    for e in d["weak_incompatibilities"]:
        i, j = int(e[0]), int(e[1])
        E2.append((i, j))
        wpen[i, j] = float(e[2]) if len(e) >= 3 else float(-int(-(gamma * (val[i] + val[j])) // 1))

    vbar = sorted({i for pair in E1 + E2 for i in pair})
    out_a = {i: [] for i in V}
    in_a = {i: [] for i in V}
    for i, j in A:
        out_a[i].append(j)
        in_a[j].append(i)
    prof_from = {i: [] for i in vbar}
    for i, j in R:
        if i in prof_from:
            prof_from[i].append(j)
    tgt = {(i, j): (j if i == dep else i) for i, j in R}

    x = {(i, j): f"x_{i}_{j}" for i, j in A}
    y = {(i, j): f"y_{i}_{j}" for i, j in R}
    z = {i: f"z_{i}" for i in vbar}
    u = {(i, j): f"u_{i}_{j}" for i, j in E2}
    f = {(i, j): f"f_{i}_{j}" for i, j in A}

    vars_list = [{"name": nm, "type": "integer", "lb": 0, "ub": None} for nm in x.values()]
    vars_list += [{"name": nm, "type": "binary", "lb": 0, "ub": 1} for nm in y.values()]
    vars_list += [{"name": nm, "type": "continuous", "lb": 0, "ub": 1} for nm in (*z.values(), *u.values())]
    vars_list += [{"name": nm, "type": "continuous", "lb": 0, "ub": None} for nm in f.values()]

    obj = {
        **{y[i, j]: prof[i, j] for i, j in R},
        **{x[i, j]: -cost[i, j] for i, j in A},
        **{u[i, j]: -wpen[i, j] for i, j in E2},
    }

    rows = []
    for i, j in R:
        rows.append(({x[i, j]: 1, y[i, j]: -1}, ">=", 0))
    for j in V:
        co = {**{x[j, k]: 1 for k in out_a[j] if k != j}, **{x[i, j]: -1 for i in in_a[j] if i != j}}
        rows.append((co, "=", 0))
        if j != dep:
            cf = {y[a]: -1 for a in R if tgt[a] == j}
            for i in in_a[j]:
                if i != j:
                    cf[f[i, j]] = 1
            for k in out_a[j]:
                if k != j:
                    cf[f[j, k]] = -1
            rows.append((cf, "=", 0))
    for i in vbar:
        for j in prof_from[i]:
            rows.append(({y[i, j]: 1, z[i]: -1}, "<=", 0))
    for i, j in E1:
        rows.append(({z[i]: 1, z[j]: 1}, "<=", 1))
    for i, j in E2:
        rows.append(({z[i]: 1, z[j]: 1, u[i, j]: -1}, "<=", 1))
    for i, j in A:
        rows.append(({f[i, j]: 1, x[i, j]: -M}, "<=", 0))

    return {
        "variables": vars_list,
        "objective": {"sense": "max", "coefficients": obj, "constant": 0},
        "constraints": [{"name": f"c{k}", "coefficients": co, "sense": s, "rhs": b} for k, (co, s, b) in enumerate(rows)],
    }
