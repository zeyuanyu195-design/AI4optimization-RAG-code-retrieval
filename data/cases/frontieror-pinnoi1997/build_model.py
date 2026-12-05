def build_model():
    d = read_json("data/instance.json")
    p = {int(t): float(v) for t, v in d["task_processing_times"].items()}
    tasks = list(p.keys())
    c = float(d["cycle_time"])
    S_star = int(d["num_stations"])
    arcs = [(int(a[0]), int(a[1])) for a in d["precedence_arcs"]]

    M = {t: set() for t in tasks}
    R = {t: set() for t in tasks}
    for i, j in arcs:
        M[j].update([i])
        R[i].update([j])

    A = {t: set(M[t]) for t in tasks}
    B = {t: set(R[t]) for t in tasks}
    for _ in range(len(tasks)):
        for t in tasks:
            A[t].update([u for v in list(A[t]) for u in M[v]])
            B[t].update([u for v in list(B[t]) for u in R[v]])

    Ep = {int(k): int(v) for k, v in d.get("earliest_station", {}).items()}
    Lp = {int(k): int(v) for k, v in d.get("latest_station", {}).items()}
    E, L = {}, {}
    for i in tasks:
        re = (sum(p[k] for k in A[i]) + p[i]) / c
        ec = max(1, int(re) + (re > int(re)))
        rl = (p[i] + sum(p[k] for k in B[i])) / c
        lc = min(S_star, S_star + 1 - (int(rl) + (rl > int(rl))))
        ei = max(ec, Ep.get(i, 1))
        li = min(lc, Lp.get(i, S_star))
        if ei > li:
            ei, li = ec, lc
        E[i], L[i] = ei, li

    T_s = {s: [] for s in range(1, S_star + 1)}
    x = {}
    variables = []
    for i in tasks:
        for s in range(E[i], L[i] + 1):
            T_s[s].append(i)
            x[s, i] = f"x[{s},{i}]"
            variables.append({"name": x[s, i], "type": "binary", "lb": 0, "ub": 1})
    variables.append({"name": "z_max", "type": "continuous", "lb": 0, "ub": None})

    constraints = []
    for i in tasks:
        constraints.append({
            "name": f"assign[{i}]",
            "coefficients": {x[s, i]: 1 for s in range(E[i], L[i] + 1)},
            "sense": "=",
            "rhs": 1,
        })
    for i, j in arcs:
        co = {x[s, i]: s for s in range(E[i], L[i] + 1)}
        for s in range(E[j], L[j] + 1):
            co[x[s, j]] = co.get(x[s, j], 0) - s
        constraints.append({"name": f"prec[{i},{j}]", "coefficients": co, "sense": "<=", "rhs": 0})
    for s in range(1, S_star + 1):
        if T_s[s]:
            constraints.append({
                "name": f"capacity[{s}]",
                "coefficients": {x[s, i]: p[i] for i in T_s[s]},
                "sense": "<=",
                "rhs": c,
            })
    for s in range(1, S_star + 1):
        if T_s[s]:
            co = {x[s, i]: p[i] for i in T_s[s]}
            co["z_max"] = 1
            constraints.append({"name": f"idle[{s}]", "coefficients": co, "sense": ">=", "rhs": c})
        else:
            constraints.append({"name": f"idle_empty[{s}]", "coefficients": {"z_max": 1}, "sense": ">=", "rhs": c})

    rz = (c * S_star - sum(p[i] for i in tasks)) / c
    z_lb = int(rz) - (rz < int(rz))
    if z_lb > 0:
        constraints.append({"name": "z_lower_bound", "coefficients": {"z_max": 1}, "sense": ">=", "rhs": z_lb})

    return {
        "variables": variables,
        "objective": {"sense": "min", "coefficients": {"z_max": 1}, "constant": 0},
        "constraints": constraints,
    }
