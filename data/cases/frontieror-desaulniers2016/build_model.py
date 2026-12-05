def build_model():
    d = read_json("data/instance.json")
    n, T, m, Q = int(d["num_customers"]), int(d["num_periods"]), int(d["num_vehicles"]), float(d["vehicle_capacity"])
    dist, h = d["distance_matrix"], [float(v) for v in d["holding_costs"]]
    cd, sp = d["customer_demands"], [float(v) for v in d["supplier_production"]]
    cap, i0 = [float(v) for v in d["inventory_capacities"]], [float(v) for v in d["initial_inventories"]]
    N, V, P, K = list(range(1, n + 1)), list(range(n + 1)), list(range(1, T + 1)), list(range(m))
    x = {(i, j, p, k): f"x_{i}_{j}_{p}_{k}" for p in P for k in K for i in V for j in V if i != j}
    z = {(i, p, k): f"z_{i}_{p}_{k}" for i in N for p in P for k in K}
    q = {(i, p, k): f"q_{i}_{p}_{k}" for i in N for p in P for k in K}
    Iv = {(i, p): f"I_{i}_{p}" for i in V for p in P}
    u = {(i, p, k): f"u_{i}_{p}_{k}" for i in N for p in P for k in K}
    o = {(i, p, k): f"o_{i}_{p}_{k}" for i in N for p in P for k in K}
    vars_ = [{"name": nm, "type": "binary", "lb": 0, "ub": 1} for nm in (*x.values(), *z.values())]
    vars_ += [{"name": nm, "type": "continuous", "lb": 0, "ub": None} for nm in (*q.values(), *Iv.values())]
    vars_ += [{"name": nm, "type": "continuous", "lb": 0, "ub": Q} for nm in u.values()]
    vars_ += [{"name": nm, "type": "continuous", "lb": 0, "ub": float(n)} for nm in o.values()]
    obj = {**{x[i, j, p, k]: float(dist[i][j]) for i, j, p, k in x}, **{Iv[i, p]: h[i] for i, p in Iv}}
    rows = []
    for p in P:
        co = {**{q[i, p, k]: 1.0 for i in N for k in K}, Iv[0, p]: 1.0}
        if p > 1:
            co[Iv[0, p - 1]] = -1.0
        rows.append((co, "=", (i0[0] if p == 1 else 0.0) + sp[p - 1]))
        rows.append(({Iv[0, p]: 1.0}, "<=", cap[0]))
        for k in range(m - 1):
            rows.append(({**{x[0, j, p, k]: 1.0 for j in N}, **{x[0, j, p, k + 1]: -1.0 for j in N}}, ">=", 0.0))
    for i in N:
        for p in P:
            dem = float(cd[i - 1][p - 1])
            co = {**{q[i, p, k]: -1.0 for k in K}, Iv[i, p]: 1.0}
            cap_co = {q[i, p, k]: 1.0 for k in K}
            if p > 1:
                co[Iv[i, p - 1]] = -1.0
                cap_co[Iv[i, p - 1]] = 1.0
            rows.append((co, "=", (i0[i] if p == 1 else 0.0) - dem))
            rows.append((cap_co, "<=", cap[i] - (i0[i] if p == 1 else 0.0)))
            rows.append(({z[i, p, k]: 1.0 for k in K}, "<=", 1.0))
    for p in P:
        for k in K:
            rows.append(({x[0, j, p, k]: 1.0 for j in N}, "<=", 1.0))
            rows.append(({**{x[0, j, p, k]: 1.0 for j in N}, **{x[j, 0, p, k]: -1.0 for j in N}}, "=", 0.0))
            rows.append(({q[i, p, k]: 1.0 for i in N}, "<=", Q))
            for i in N:
                rows.append(({q[i, p, k]: 1.0, z[i, p, k]: -cap[i]}, "<=", 0.0))
                rows.append(({**{x[j, i, p, k]: 1.0 for j in V if j != i}, z[i, p, k]: -1.0}, "=", 0.0))
                rows.append(({**{x[i, j, p, k]: 1.0 for j in V if j != i}, z[i, p, k]: -1.0}, "=", 0.0))
                rows.append(({q[i, p, k]: 1.0, u[i, p, k]: -1.0}, "<=", 0.0))
                rows.append(({o[i, p, k]: 1.0, z[i, p, k]: -1.0}, ">=", 0.0))
                rows.append(({o[i, p, k]: 1.0, z[i, p, k]: -float(n)}, "<=", 0.0))
                for j in N:
                    if i != j:
                        rows.append(({u[i, p, k]: 1.0, u[j, p, k]: -1.0, x[i, j, p, k]: Q, q[j, p, k]: 1.0}, "<=", Q))
                        rows.append(({o[i, p, k]: 1.0, o[j, p, k]: -1.0, x[i, j, p, k]: float(n + 1)}, "<=", float(n)))
    return {
        "variables": vars_,
        "objective": {"sense": "min", "coefficients": obj, "constant": 0.0},
        "constraints": [{"name": f"c{idx}", "coefficients": co, "sense": s, "rhs": b} for idx, (co, s, b) in enumerate(rows)],
    }
