def build_model():
    d = read_json("data/instance.json")
    n, H, C = int(d["num_retailers"]), int(d["time_horizon"]), float(d["vehicle_capacity"])
    sup, dist = d["supplier"], d["distance_matrix"]
    B0, r0, h0 = float(sup["starting_inventory"]), float(sup["production_rate"]), float(sup["inventory_cost"])
    r, U, I0, h = {}, {}, {}, {}
    for rt in d["retailers"]:
        s = int(rt["id"])
        r[s], U[s], I0[s], h[s] = float(rt["demand"]), float(rt["max_inventory"]), float(rt["starting_inventory"]), float(rt["inventory_cost"])
    M, MP, T, TP = list(range(1, n + 1)), list(range(n + 1)), list(range(1, H + 1)), list(range(1, H + 2))
    x = {(s, t): f"x_{s}_{t}" for s in M for t in T}
    B = {t: f"B_{t}" for t in TP}
    Iv = {(s, t): f"I_{s}_{t}" for s in M for t in TP}
    z = {(i, t): f"z_{i}_{t}" for i in MP for t in T}
    y = {(i, j, t): f"y_{i}_{j}_{t}" for t in T for i in MP for j in MP if j < i}
    V = [{"name": nm, "type": "continuous", "lb": 0, "ub": None} for nm in (*x.values(), *Iv.values())]
    V += [{"name": nm, "type": "continuous", "lb": None, "ub": None} for nm in B.values()]
    V += [{"name": nm, "type": "binary", "lb": 0, "ub": 1} for nm in z.values()]
    V += [{"name": y[i, j, t], "type": "integer" if j == 0 else "binary", "lb": 0, "ub": 2 if j == 0 else 1} for i, j, t in y]
    obj = {**{B[t]: h0 for t in TP}, **{Iv[s, t]: h[s] for s in M for t in TP}, **{y[i, j, t]: float(dist[i][j]) for i, j, t in y}}
    rows = [({B[1]: 1}, "=", B0)]
    for t in TP[1:]:
        rows.append(({**{x[s, t - 1]: 1 for s in M}, B[t]: 1, B[t - 1]: -1}, "=", r0))
    for s in M:
        rows.append(({Iv[s, 1]: 1}, "=", I0[s]))
        for t in TP[1:]:
            rows.append(({Iv[s, t]: 1, Iv[s, t - 1]: -1, x[s, t - 1]: -1}, "=", -r[s]))
    for t in T:
        xs = {x[s, t]: 1 for s in M}
        rows.append(({**{x[s, t]: -1 for s in M}, B[t]: 1}, ">=", 0))
        rows.append((xs, "<=", C))
        rows.append(({**xs, z[0, t]: -C}, "<=", 0))
        for s in M:
            rows.append(({x[s, t]: 1, Iv[s, t]: 1, z[s, t]: -U[s]}, ">=", 0))
            rows.append(({x[s, t]: 1, Iv[s, t]: 1}, "<=", U[s]))
            rows.append(({x[s, t]: 1, z[s, t]: -U[s]}, "<=", 0))
        for i in MP:
            co = {z[i, t]: -2}
            for j in MP:
                if j < i:
                    co[y[i, j, t]] = 1
                elif j > i:
                    co[y[j, i, t]] = 1
            rows.append((co, "=", 0))
    for mask in range(1, 1 << n):
        S = [s for s in M if (mask >> (s - 1)) & 1]
        if len(S) >= 2:
            for t in T:
                ey = {y[i, j, t]: 1 for i in S for j in S if j < i}
                for k in S:
                    rows.append(({**ey, **{z[i, t]: -1 for i in S if i != k}}, "<=", 0))
    return {
        "variables": V,
        "objective": {"sense": "min", "coefficients": obj, "constant": 0},
        "constraints": [{"name": f"c{i}", "coefficients": co, "sense": s, "rhs": b} for i, (co, s, b) in enumerate(rows)],
    }
