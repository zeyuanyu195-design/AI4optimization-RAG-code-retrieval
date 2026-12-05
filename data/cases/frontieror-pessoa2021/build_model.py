def build_model():
    d = read_json("data/instance.json")
    n, m, C = int(d["num_customers"]), int(d["num_vehicles"]), float(d["vehicle_capacity"])
    G, dist = int(d["uncertainty_set"]["Gamma"]), d["distance_matrix"]
    V, V0, K = list(range(n + 1)), list(range(1, n + 1)), list(range(G + 1))
    bd, hd = {}, {}
    for c in d["customers"]:
        cid = int(c["id"])
        bd[cid], hd[cid] = float(c["nominal_demand"]), float(c["demand_deviation"])
    x = {(i, j): f"x_{i}_{j}" for i in V for j in V if i != j}
    u = {(i, g): f"u_{i}_{g}" for i in V0 for g in K}
    vars_list = [{"name": x[i, j], "type": "binary", "lb": 0, "ub": 1} for i, j in x]
    vars_list += [{"name": u[i, g], "type": "continuous", "lb": bd[i] + (hd[i] if g else 0.0), "ub": C} for i in V0 for g in K]
    obj = {x[i, j]: float(dist[i][j]) for i, j in x if dist[i][j]}
    rows = []
    for j in V0:
        rows.append(({x[i, j]: 1 for i in V if i != j}, "=", 1))
        rows.append(({x[j, i]: 1 for i in V if i != j}, "=", 1))
    rows.append(({x[0, j]: 1 for j in V0}, "=", m))
    rows.append(({x[i, 0]: 1 for i in V0}, "=", m))
    for i in V0:
        for j in V0:
            if i != j:
                for g in K:
                    rows.append(({u[i, g]: 1, u[j, g]: -1, x[i, j]: C}, "<=", C - bd[j]))
                    if g > 0:
                        rows.append(({u[i, g - 1]: 1, u[j, g]: -1, x[i, j]: C}, "<=", C - bd[j] - hd[j]))
            if i < j:
                rows.append(({x[i, j]: 1, x[j, i]: 1}, "<=", 1))
    return {
        "variables": vars_list,
        "objective": {"sense": "min", "coefficients": obj, "constant": 0},
        "constraints": [{"name": f"c{k}", "coefficients": co, "sense": s, "rhs": b} for k, (co, s, b) in enumerate(rows)],
    }
