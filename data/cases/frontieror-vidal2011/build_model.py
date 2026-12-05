def build_model():
    data = read_json("data/instance.json")
    n, d, t, m = int(data["n"]), int(data["d"]), int(data["t"]), int(data["m"])
    Q, T = float(data["vehicle_capacity"]), float(data["route_duration_limit"])
    D, C, V = list(range(d)), list(range(d, d + n)), list(range(d + n))
    K, L = list(range(1, m + 1)), list(range(1, t + 1))

    coords, q, tau, pats = {}, {}, {}, {}
    for dep in data["depots"]:
        o = int(dep["id"])
        coords[o], q[o], tau[o] = (float(dep["x"]), float(dep["y"])), 0.0, 0.0
    for cust in data["customers"]:
        vi = d + int(cust["id"])
        coords[vi] = (float(cust["x"]), float(cust["y"]))
        q[vi], tau[vi] = float(cust["demand"]), float(cust["service_duration"])
        pats[vi] = [set(pat) for pat in cust["pattern_list"]]

    c = {(i, j): ((coords[i][0] - coords[j][0]) ** 2 + (coords[i][1] - coords[j][1]) ** 2) ** 0.5 for i in V for j in V if i != j}

    y = {(i, p, o): f"y[{i},{p},{o}]" for i in C for p in range(len(pats[i])) for o in D}
    x = {(i, j, k, l, o): f"x[{i},{j},{k},{l},{o}]" for o in D for l in L for k in K for i in V for j in V if i != j}

    variables = [{"name": nm, "type": "binary", "lb": 0, "ub": 1} for nm in list(y.values()) + list(x.values())]
    objective = {"sense": "min", "coefficients": {nm: c[i, j] for (i, j, k, l, o), nm in x.items()}, "constant": 0.0}

    rows = []
    for i in C:
        rows.append(({y[i, p, o]: 1.0 for p in range(len(pats[i])) for o in D}, "=", 1.0))
        for o in D:
            for l in L:
                co = {x[i, j, k, l, o]: 1.0 for k in K for j in V if j != i}
                for p, pat in enumerate(pats[i]):
                    if l in pat:
                        co[y[i, p, o]] = -1.0
                rows.append((co, "=", 0.0))

    subsets = [[C[b] for b in range(n) if (mask >> b) & 1] for mask in range(3, 1 << n)]
    subsets = [S for S in subsets if len(S) >= 2]

    for o in D:
        for k in K:
            for l in L:
                rows.append(({x[o, j, k, l, o]: 1.0 for j in V if j != o}, "<=", 1.0))
                for i in D:
                    if i != o:
                        rows.append(({x[i, j, k, l, o]: 1.0 for j in V if j != i}, "=", 0.0))
                for i in V:
                    co = {x[j, i, k, l, o]: 1.0 for j in V if j != i}
                    co.update({x[i, j, k, l, o]: -1.0 for j in V if j != i})
                    rows.append((co, "=", 0.0))
                rows.append(({x[i, j, k, l, o]: q[i] for i in C for j in V if i != j and q[i] != 0.0}, "<=", Q))
                rows.append(({x[i, j, k, l, o]: c[i, j] + tau[i] for i in V for j in V if i != j}, "<=", T))
                for S in subsets:
                    rows.append(({x[i, j, k, l, o]: 1.0 for i in S for j in S if i != j}, "<=", float(len(S) - 1)))

    constraints = [{"name": f"c{idx}", "coefficients": co, "sense": s, "rhs": rhs} for idx, (co, s, rhs) in enumerate(rows)]
    return {"variables": variables, "objective": objective, "constraints": constraints}
