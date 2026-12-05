def build_model():
    dat = read_json("data/instance.json")
    ns, nc, nv, Q = int(dat["num_delivery_sites"]), int(dat["num_customers"]), int(dat["num_vehicles"]), float(dat["vehicle_capacity"])
    c, fc = dat["routing_cost_matrix"], dat["assignment_cost_matrix"]
    S, K, V = list(range(1, ns + 1)), list(range(1, nc + 1)), list(range(1, nv + 1))
    N = [0] + S
    dem = {int(cu["id"]): float(cu["demand"]) for cu in dat["customers"]}
    s = {(i, k): f"s_{i}_{k}" for i in S for k in K}
    e = {(v, i, j): f"e_{v}_{i}_{j}" for v in V for i in N for j in N if i != j}
    th = {(v, i, k): f"th_{v}_{i}_{k}" for v in V for i in S for k in K}
    q = {(v, i): f"q_{v}_{i}" for v in V for i in S}
    vars_list = [{"name": nm, "type": "binary", "lb": 0, "ub": 1} for nm in (*s.values(), *e.values())]
    vars_list += [{"name": nm, "type": "continuous", "lb": 0, "ub": None} for nm in (*th.values(), *q.values())]
    obj = {**{e[v, i, j]: float(c[i][j]) for v, i, j in e if c[i][j]}, **{s[i, k]: float(fc[k - 1][i - 1]) for i, k in s if fc[k - 1][i - 1]}}
    rows = []
    for j in S:
        rows.append(({e[v, i, j]: 1 for v in V for i in N if i != j}, "<=", 1))
    for v in V:
        rows.append(({e[v, 0, j]: 1 for j in S}, "<=", 1))
        for j in N:
            rows.append(({**{e[v, i, j]: 1 for i in N if i != j}, **{e[v, j, i]: -1 for i in N if i != j}}, "=", 0))
        for i in S:
            out_e = {e[v, i, j]: 1 for j in N if j != i}
            for j in S:
                if i != j:
                    rows.append(({**{s[j, k]: dem[k] for k in K}, q[v, i]: 1, q[v, j]: -1, e[v, i, j]: 2 * Q, e[v, j, i]: Q}, "<=", 2 * Q))
            for k in K:
                rows.append(({**out_e, s[i, k]: 1, th[v, i, k]: -1}, "<=", 1))
                rows.append(({**{nm: -1 for nm in out_e}, th[v, i, k]: 1}, "<=", 0))
                rows.append(({th[v, i, k]: 1, s[i, k]: -1}, "<=", 0))
            rows.append(({**{nm: -Q for nm in out_e}, q[v, i]: 1}, "<=", 0))
            rows.append(({**{th[v, i, k]: dem[k] for k in K}, q[v, i]: -1}, "<=", 0))
    for k in K:
        rows.append(({th[v, i, k]: 1 for v in V for i in S}, "=", 1))
    return {
        "variables": vars_list,
        "objective": {"sense": "min", "coefficients": obj, "constant": 0},
        "constraints": [{"name": f"c{m}", "coefficients": co, "sense": sn, "rhs": b} for m, (co, sn, b) in enumerate(rows)],
    }
