def build_model():
    ac_rows = read_csv("data/aircraft.csv")
    rt_rows = read_csv("data/routes.csv")
    ar_rows = read_csv("data/aircraft_routes.csv")
    dd_rows = read_csv("data/demand_distributions.csv")

    I = [r["aircraft_type"] for r in ac_rows]
    J = [r["route"] for r in rt_rows]
    aa = {r["aircraft_type"]: float(r["available"]) for r in ac_rows}
    k = {r["route"]: float(r["bumping_cost_per_unit"]) for r in rt_rows}
    IJ = [(r["aircraft_type"], r["route"]) for r in ar_rows]
    cost = {(r["aircraft_type"], r["route"]): float(r["cost_per_aircraft"]) for r in ar_rows}
    cap = {(r["aircraft_type"], r["route"]): float(r["passenger_capacity"]) for r in ar_rows}

    dist = {j: [] for j in J}
    for r in dd_rows:
        pr = float(r["probability"])
        if pr > 0:
            dist[r["route"]].append((float(r["demand"]), pr))

    scen = [({}, 1.0)]
    for j in J:
        scen = [({**dm, j: d}, pr * p) for dm, pr in scen for d, p in dist[j]]

    S = list(range(len(scen)))
    x = {(i, j): f"x[{i},{j}]" for i, j in IJ}
    z = {j: f"z[{j}]" for j in J}
    bs = {(j, s): f"bs[{j},s{s + 1}]" for j in J for s in S}

    variables = [{"name": x[i, j], "type": "continuous", "lb": 0, "ub": None} for i, j in IJ]
    variables += [{"name": z[j], "type": "continuous", "lb": 0, "ub": None} for j in J]
    variables += [{"name": bs[j, s], "type": "continuous", "lb": 0, "ub": None} for j in J for s in S]

    obj = {x[i, j]: cost[i, j] for i, j in IJ}
    for s in S:
        pr = scen[s][1]
        for j in J:
            obj[bs[j, s]] = k[j] * pr

    constraints = []
    for i in I:
        constraints.append({"name": f"ab[{i}]", "coefficients": {x[ii, j]: 1.0 for ii, j in IJ if ii == i}, "sense": "<=", "rhs": aa[i]})
    for j in J:
        coef = {x[i, jj]: -cap[i, jj] for i, jj in IJ if jj == j}
        coef[z[j]] = 1.0
        constraints.append({"name": f"cb[{j}]", "coefficients": coef, "sense": "=", "rhs": 0.0})
    for s in S:
        dm = scen[s][0]
        for j in J:
            constraints.append({"name": f"dbs[{j},s{s + 1}]", "coefficients": {z[j]: 1.0, bs[j, s]: 1.0}, "sense": ">=", "rhs": dm[j]})

    return {"variables": variables, "objective": {"sense": "min", "coefficients": obj, "constant": 0.0}, "constraints": constraints}
