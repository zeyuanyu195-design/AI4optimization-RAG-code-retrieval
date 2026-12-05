def build_model():
    d = read_json("data/instance.json")
    n, C, od = int(d["num_customers"]), float(d["vehicle_capacity"]), d["distance_matrix"]
    L, B = list(range(1, n + 1)), list(range(n + 1, 2 * n + 1))
    LB = L + B
    V = [0] + LB
    q = {0: 0.0}
    for c in d["customers"]:
        cid = int(c["id"])
        q[cid], q[n + cid] = float(c["delivery_demand"]), float(c["pickup_demand"])
    dist = {(i, j): float(od[i if i <= n else i - n][j if j <= n else j - n]) for i in V for j in V}
    for i in L:
        dist[i, n + i] = dist[n + i, i] = 0.0
    x = {(i, j): f"x_{i}_{j}" for i in V for j in V}
    R = {(i, j): f"R_{i}_{j}" for i in V for j in V}
    P = {(i, j): f"P_{i}_{j}" for i in V for j in V}
    vars_list = [{"name": x[i, j], "type": "binary", "lb": 0, "ub": 1} for i in V for j in V]
    vars_list += [{"name": R[i, j], "type": "continuous", "lb": 0, "ub": None} for i in V for j in V]
    vars_list += [{"name": P[i, j], "type": "continuous", "lb": 0, "ub": None} for i in V for j in V]
    obj = {x[i, j]: dist[i, j] for i in V for j in V if dist[i, j]}
    rows = []
    for j in LB:
        rows.append(({x[i, j]: 1 for i in V}, "=", 1))
        rows.append(({x[j, i]: 1 for i in V}, "=", 1))
    for j in L:
        rows.append(({**{R[i, j]: 1 for i in V if i != j}, **{R[j, i]: -1 for i in V if i != j}}, "=", q[j]))
        rows.append(({**{P[i, j]: 1 for i in V if i != j}, **{P[j, i]: -1 for i in V if i != j}}, "=", 0))
    for j in B:
        rows.append(({**{R[i, j]: 1 for i in V if i != j}, **{R[j, i]: -1 for i in V if i != j}}, "=", 0))
        rows.append(({**{P[i, j]: 1 for i in V if i != j}, **{P[j, i]: -1 for i in V if i != j}}, "=", -q[j]))
    rows.append(({P[0, i]: 1 for i in LB}, "=", 0))
    rows.append(({R[i, 0]: 1 for i in LB}, "=", 0))
    for i in V:
        for j in V:
            rows.append(({R[i, j]: 1, P[i, j]: 1, x[i, j]: -C}, "<=", 0))
        rows.append(({x[i, i]: 1}, "=", 0))
    for i in L:
        rows.append(({x[n + i, i]: 1}, "=", 0))
    td, tp = sum(q[i] for i in L) / C, sum(q[i] for i in B) / C
    rows.append(({x[0, i]: 1 for i in LB}, ">=", int(td) + (1 if td > int(td) else 0)))
    rows.append(({x[0, i]: 1 for i in LB}, ">=", int(tp) + (1 if tp > int(tp) else 0)))
    for i in LB:
        for j in LB:
            if i < j:
                rows.append(({x[i, j]: 1, x[j, i]: 1}, "<=", 1))
    rows.append(({**{x[0, j]: 1 for j in LB}, **{x[j, 0]: -1 for j in LB}}, "=", 0))
    return {
        "variables": vars_list,
        "objective": {"sense": "min", "coefficients": obj, "constant": 0},
        "constraints": [{"name": f"c{k}", "coefficients": co, "sense": s, "rhs": b} for k, (co, s, b) in enumerate(rows)],
    }
