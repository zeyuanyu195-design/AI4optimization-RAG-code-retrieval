def build_model():
    d = read_json("data/instance.json")
    n, tt, dt = int(d["num_customers"]), d["truck_travel_times"], d["drone_travel_times"]
    N, dest = list(range(1, n + 1)), n + 1
    V = [0] + N + [dest]
    A = [(0, j) for j in N] + [(i, j) for i in N for j in N if i != j] + [(i, dest) for i in N]
    tT = {(i, j): float(tt[0 if i == dest else i][0 if j == dest else j]) for i, j in A}
    tD = {(i, j): float(dt[0 if i == dest else i][0 if j == dest else j]) for i, j in A}
    M = float(sum(tt[i][j] for i in range(n + 1) for j in range(n + 1)))
    xT = {(i, j): f"xT_{i}_{j}" for i, j in A}
    xD = {(i, j): f"xD_{i}_{j}" for i, j in A}
    yT, yD, yC = {i: f"yT_{i}" for i in N}, {i: f"yD_{i}" for i in N}, {i: f"yC_{i}" for i in N}
    a = {i: f"a_{i}" for i in V}
    vars_list = [{"name": nm, "type": "binary", "lb": 0, "ub": 1} for nm in (*xT.values(), *xD.values(), *yT.values(), *yD.values(), *yC.values())]
    vars_list += [{"name": a[i], "type": "continuous", "lb": 0, "ub": None} for i in V]
    rows = []
    for i in N:
        oa = [(u, v) for u, v in A if u == i]
        ia = [(u, v) for u, v in A if v == i]
        rows.append(({**{xT[u, v]: 1 for u, v in oa}, **{xT[u, v]: -1 for u, v in ia}}, "=", 0))
        rows.append(({**{xT[u, v]: 1 for u, v in oa}, yT[i]: -1, yC[i]: -1}, "=", 0))
        rows.append(({**{xD[u, v]: 1 for u, v in oa}, **{xD[u, v]: -1 for u, v in ia}}, "=", 0))
        rows.append(({**{xD[u, v]: 1 for u, v in oa}, yD[i]: -1, yC[i]: -1}, "=", 0))
        rows.append(({yT[i]: 1, yD[i]: 1, yC[i]: 1}, "=", 1))
        rows.append(({xD[0, i]: 1, xD[i, dest]: 1}, "<=", 1))
    rows.append(({xT[0, j]: 1 for j in N}, "=", 1))
    rows.append(({xT[i, dest]: 1 for i in N}, "=", 1))
    rows.append(({xD[0, j]: 1 for j in N}, "=", 1))
    rows.append(({xD[i, dest]: 1 for i in N}, "=", 1))
    for i, j in A:
        rows.append(({a[i]: 1, a[j]: -1, xT[i, j]: M}, "<=", M - tT[i, j]))
        rows.append(({a[i]: 1, a[j]: -1, xD[i, j]: M}, "<=", M - tD[i, j]))
    for i in N:
        for j in N:
            if i < j:
                rows.append(({xD[i, j]: 1, xD[j, i]: 1, yC[i]: -1, yC[j]: -1}, "<=", 0))
    rows.append(({a[0]: 1}, "=", 0))
    rows.append(({**{xT[i, j]: tT[i, j] for i, j in A if tT[i, j]}, a[dest]: -1}, "<=", 0))
    rows.append(({**{xD[i, j]: tD[i, j] for i, j in A if tD[i, j]}, a[dest]: -1}, "<=", 0))
    return {
        "variables": vars_list,
        "objective": {"sense": "min", "coefficients": {a[dest]: 1.0}, "constant": 0},
        "constraints": [{"name": f"c{k}", "coefficients": co, "sense": s, "rhs": b} for k, (co, s, b) in enumerate(rows)],
    }
