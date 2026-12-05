def build_model():
    W = [r["worker"] for r in read_csv("data/workers.csv")]
    T = [r["task"] for r in read_csv("data/tasks.csv")]
    cost = {(r["worker"], r["task"]): float(r["cost"]) for r in read_csv("data/costs.csv")}
    pair_rows = read_csv("data/allowed_pairs.csv")
    groups = {}
    for r in pair_rows:
        g, k = r["group"], r["pair_index"]
        if g not in groups:
            groups[g] = []
        groups[g].append((k, r["worker_a"], r["worker_b"]))

    x = {(w, t): f"x[{w},{t}]" for w in W for t in T}
    y = {w: f"work[{w}]" for w in W}
    p = {(g, k): f"p[{g},{k}]" for g, lst in groups.items() for k, _, _ in lst}

    variables = (
        [{"name": x[w, t], "type": "binary", "lb": 0, "ub": 1} for w in W for t in T]
        + [{"name": y[w], "type": "binary", "lb": 0, "ub": 1} for w in W]
        + [{"name": p[g, k], "type": "binary", "lb": 0, "ub": 1} for g, lst in groups.items() for k, _, _ in lst]
    )
    objective = {"sense": "min", "coefficients": {x[w, t]: cost[w, t] for w in W for t in T}, "constant": 0}
    constraints = []
    for w in W:
        constraints.append({"name": f"worker_cap[{w}]", "coefficients": {x[w, t]: 1 for t in T}, "sense": "<=", "rhs": 1})
    for t in T:
        constraints.append({"name": f"task_assign[{t}]", "coefficients": {x[w, t]: 1 for w in W}, "sense": "=", "rhs": 1})
    for w in W:
        co = {x[w, t]: -1 for t in T}
        co[y[w]] = 1
        constraints.append({"name": f"work_def[{w}]", "coefficients": co, "sense": "=", "rhs": 0})
    for g, lst in groups.items():
        for k, wa, wb in lst:
            co = {y[wa]: 1, y[wb]: 1, p[g, k]: -2}
            constraints.append({"name": f"pair_lb[{g},{k}]", "coefficients": co, "sense": ">=", "rhs": 0})
            constraints.append({"name": f"pair_ub[{g},{k}]", "coefficients": co.copy(), "sense": "<=", "rhs": 1})
        constraints.append({"name": f"group_sel[{g}]", "coefficients": {p[g, k]: 1 for k, _, _ in lst}, "sense": "=", "rhs": 1})

    return {"variables": variables, "objective": objective, "constraints": constraints}
