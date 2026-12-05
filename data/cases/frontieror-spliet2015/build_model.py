def build_model():
    d = read_json("data/instance.json")
    n, Q, dist = int(d["num_customers"]), float(d["vehicle_capacity"]), d["distance_matrix"]
    custs, scens, dtw = d["customers"], d["scenarios"], d["depot"]["exogenous_time_window"]
    VP, end_d = list(range(1, n + 1)), n + 1
    V, OM = [0] + VP + [end_d], list(range(len(scens)))
    tw = {0: (float(dtw[0]), float(dtw[1])), end_d: (float(dtw[0]), float(dtw[1]))}
    w, dem = {}, {}
    for idx, c in enumerate(custs):
        cid = int(c["id"])
        tw[cid] = (float(c["exogenous_time_window"][0]), float(c["exogenous_time_window"][1]))
        w[cid] = float(c["endogenous_time_window_width"])
        for om, sc in enumerate(scens):
            dem[cid, om] = float(sc["demands"][idx])
    pr = [float(sc["probability"]) for sc in scens]
    A = [(0, j) for j in VP] + [(i, j) for i in VP for j in VP if i != j] + [(i, end_d) for i in VP]
    z = {(i, j, om): f"z_{i}_{j}_{om}" for om in OM for i, j in A}
    tv = {(v, om): f"t_{v}_{om}" for om in OM for v in V}
    y = {v: f"y_{v}" for v in VP}
    u = {(v, om): f"u_{v}_{om}" for om in OM for v in VP}
    vars_list = [{"name": z[i, j, om], "type": "binary", "lb": 0, "ub": 1} for om in OM for i, j in A]
    vars_list += [{"name": tv[v, om], "type": "continuous", "lb": tw[v][0], "ub": tw[v][1]} for om in OM for v in V]
    vars_list += [{"name": y[v], "type": "continuous", "lb": tw[v][0], "ub": tw[v][1] - w[v]} for v in VP]
    vars_list += [{"name": u[v, om], "type": "continuous", "lb": dem[v, om], "ub": Q} for om in OM for v in VP]
    obj = {z[i, j, om]: pr[om] * float(dist[i][j]) for om in OM for i, j in A if pr[om] * float(dist[i][j])}
    rows = []
    for om in OM:
        for v in VP:
            rows.append(({z[i, v, om]: 1 for i, j in A if j == v}, "=", 1))
            rows.append(({z[v, j, om]: 1 for i, j in A if i == v}, "=", 1))
        rows.append(({**{z[0, j, om]: 1 for j in VP}, **{z[i, end_d, om]: -1 for i in VP}}, "=", 0))
        for i, j in A:
            tij = float(dist[i][j])
            mij = max(0.0, tw[i][1] + tij - tw[j][0])
            rows.append(({tv[i, om]: 1, tv[j, om]: -1, z[i, j, om]: mij}, "<=", mij - tij))
            if i in VP and j in VP:
                rows.append(({u[i, om]: 1, u[j, om]: -1, z[i, j, om]: Q}, "<=", Q - dem[j, om]))
        for v in VP:
            rows.append(({y[v]: 1, tv[v, om]: -1}, "<=", 0))
            rows.append(({tv[v, om]: 1, y[v]: -1}, "<=", w[v]))
    return {
        "variables": vars_list,
        "objective": {"sense": "min", "coefficients": obj, "constant": 0},
        "constraints": [{"name": f"c{k}", "coefficients": co, "sense": s, "rhs": b} for k, (co, s, b) in enumerate(rows)],
    }
