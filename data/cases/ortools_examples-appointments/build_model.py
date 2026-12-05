def build_model():
    type_rows = read_csv("data/appointment_types.csv")
    params = {r["parameter"]: float(r["value"]) for r in read_csv("data/parameters.csv")}
    l_min, l_max = int(params["load_min"]), int(params["load_max"])
    commute, n_workers = int(params["commute_time"]), int(params["num_workers"])
    T = [r["type"] for r in type_rows]
    ratios = {r["type"]: float(r["ideal_ratio_pct"]) / 100.0 for r in type_rows}
    eff = [int(float(r["duration_minutes"])) + commute for r in type_rows]

    partials = [((), 0)]
    for sz in eff:
        partials = [(c + (k,), ld + k * sz) for c, ld in partials for k in range(l_max // sz + 1) if ld + k * sz <= l_max]
    patterns = [c for c, ld in partials if ld >= l_min]
    J = list(range(len(patterns)))
    ub = max([sum(c) for c in patterns] + [0]) * n_workers

    s = {j: f"s[{j}]" for j in J}
    y = {t: f"y[{t}]" for t in T}
    z = "num_all_items"
    d = {t: f"dev[{t}]" for t in T}

    variables = (
        [{"name": s[j], "type": "integer", "lb": 0, "ub": n_workers} for j in J]
        + [{"name": y[t], "type": "integer", "lb": 0, "ub": ub} for t in T]
        + [{"name": z, "type": "integer", "lb": 0, "ub": ub}]
        + [{"name": d[t], "type": "continuous", "lb": 0, "ub": ub} for t in T]
    )
    obj_co = {z: 1.0}
    for t in T:
        obj_co[d[t]] = -1.0
    objective = {"sense": "max", "coefficients": obj_co, "constant": 0}

    constraints = []
    for idx, t in enumerate(T):
        co = {s[j]: patterns[j][idx] for j in J if patterns[j][idx] != 0}
        co[y[t]] = -1
        constraints.append({"name": f"type_total[{t}]", "coefficients": co, "sense": "=", "rhs": 0})

    co_all = {y[t]: 1 for t in T}
    co_all[z] = -1
    constraints.append({"name": "all_items_def", "coefficients": co_all, "sense": "=", "rhs": 0})
    constraints.append({"name": "worker_count", "coefficients": {s[j]: 1 for j in J}, "sense": "=", "rhs": n_workers})

    for t in T:
        constraints.append({"name": f"dev_pos[{t}]", "coefficients": {d[t]: 1, y[t]: -1, z: ratios[t]}, "sense": ">=", "rhs": 0})
        constraints.append({"name": f"dev_neg[{t}]", "coefficients": {d[t]: 1, y[t]: 1, z: -ratios[t]}, "sense": ">=", "rhs": 0})

    return {"variables": variables, "objective": objective, "constraints": constraints}
