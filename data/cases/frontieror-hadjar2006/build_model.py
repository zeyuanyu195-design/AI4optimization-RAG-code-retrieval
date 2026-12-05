def build_model():
    data = read_json("data/instance.json")
    T = [t["id"] for t in data["tasks"]]
    K = [d["id"] for d in data["depots"]]
    v_cap = {d["id"]: float(d["capacity"]) for d in data["depots"]}

    succ, pred = {i: [] for i in T}, {i: [] for i in T}
    c_tt = {}
    for cp in data["compatible_pairs"]:
        ti, tj = cp["task_i"], cp["task_j"]
        if (ti, tj) not in c_tt:
            succ[ti].append(tj)
            pred[tj].append(ti)
        c_tt[ti, tj] = float(cp["cost"])

    c_dt = {(e["depot_id"], e["task_id"]): float(e["cost"]) for e in data["depot_to_task_costs"]}
    c_td = {(e["task_id"], e["depot_id"]): float(e["cost"]) for e in data["task_to_depot_costs"]}

    x_tt = {(i, j, k): f"x_t{i}_t{j}_c{k}" for (i, j) in c_tt for k in K}
    x_dt = {(k, j): f"x_d{k}_t{j}" for k in K for j in T if (k, j) in c_dt}
    x_td = {(i, k): f"x_t{i}_d{k}" for i in T for k in K if (i, k) in c_td}

    names = [x_tt[i, j, k] for (i, j) in c_tt for k in K]
    names += [x_dt[k, j] for k in K for j in T if (k, j) in x_dt]
    names += [x_td[i, k] for i in T for k in K if (i, k) in x_td]
    variables = [{"name": nm, "type": "binary", "lb": 0, "ub": 1} for nm in names]

    obj = {x_tt[i, j, k]: cst for (i, j), cst in c_tt.items() for k in K}
    obj.update({x_dt[k, j]: c_dt[k, j] for (k, j) in x_dt})
    obj.update({x_td[i, k]: c_td[i, k] for (i, k) in x_td})

    rows = []
    for i in T:
        co = {x_tt[i, j, k]: 1.0 for j in succ[i] for k in K}
        for k in K:
            if (i, k) in x_td:
                co[x_td[i, k]] = 1.0
        rows.append((co, "=", 1.0))

    for k in K:
        dout = {x_dt[k, j]: 1.0 for j in T if (k, j) in x_dt}
        if dout:
            rows.append((dout, "<=", v_cap[k]))

    for k in K:
        for i in T:
            co = {}
            if (k, i) in x_dt:
                co[x_dt[k, i]] = 1.0
            for p in pred[i]:
                co[x_tt[p, i, k]] = co.get(x_tt[p, i, k], 0.0) + 1.0
            for j in succ[i]:
                co[x_tt[i, j, k]] = co.get(x_tt[i, j, k], 0.0) - 1.0
            if (i, k) in x_td:
                co[x_td[i, k]] = co.get(x_td[i, k], 0.0) - 1.0
            rows.append((co, "=", 0.0))
        dco = {x_td[i, k]: 1.0 for i in T if (i, k) in x_td}
        for j in T:
            if (k, j) in x_dt:
                dco[x_dt[k, j]] = -1.0
        rows.append((dco, "=", 0.0))

    constraints = [{"name": f"c{idx}", "coefficients": c, "sense": s, "rhs": r} for idx, (c, s, r) in enumerate(rows)]
    return {"variables": variables, "objective": {"sense": "min", "coefficients": obj, "constant": 0.0}, "constraints": constraints}
