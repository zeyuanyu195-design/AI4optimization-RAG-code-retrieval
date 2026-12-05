def build_model():
    aircraft = read_csv("data/aircraft.csv")
    routes = read_csv("data/routes.csv")
    ar_rows = read_csv("data/aircraft_routes.csv")
    sc_rows = read_csv("data/demand_scenarios.csv")

    I = [r["aircraft_type"] for r in aircraft]
    aa = {r["aircraft_type"]: float(r["available"]) for r in aircraft}
    k = {r["route"]: float(r["bumping_cost_per_unit"]) for r in routes}
    A = [(r["aircraft_type"], r["route"]) for r in ar_rows]
    cost = {(r["aircraft_type"], r["route"]): float(r["cost_per_aircraft"]) for r in ar_rows}
    cap = {(r["aircraft_type"], r["route"]): float(r["passenger_capacity"]) for r in ar_rows}
    S = [(r["route"], r["state"]) for r in sc_rows]
    dd = {(r["route"], r["state"]): float(r["demand"]) for r in sc_rows}
    lam = {(r["route"], r["state"]): float(r["probability"]) for r in sc_rows}

    x = {(i, j): f"x[{i},{j}]" for i, j in A}
    y = {(j, h): f"y[{j},{h}]" for j, h in S}
    b = {(j, h): f"b[{j},{h}]" for j, h in S}

    variables = [{"name": x[i, j], "type": "continuous", "lb": 0, "ub": None} for i, j in A]
    variables += [{"name": y[j, h], "type": "continuous", "lb": 0, "ub": None} for j, h in S]
    variables += [{"name": b[j, h], "type": "continuous", "lb": 0, "ub": None} for j, h in S]

    obj = {x[i, j]: cost[i, j] for i, j in A}
    obj.update({b[j, h]: k[j] * lam[j, h] for j, h in S})

    constraints = []
    for i in I:
        constraints.append({"name": f"ab[{i}]", "coefficients": {x[ii, j]: 1 for ii, j in A if ii == i}, "sense": "<=", "rhs": aa[i]})
    for j, h in S:
        coef = {x[i, jj]: -cap[i, jj] for i, jj in A if jj == j}
        coef[y[j, h]] = 1
        constraints.append({"name": f"yd[{j},{h}]", "coefficients": coef, "sense": "<=", "rhs": 0})
        constraints.append({"name": f"bd[{j},{h}]", "coefficients": {y[j, h]: 1, b[j, h]: 1}, "sense": "=", "rhs": dd[j, h]})

    return {"variables": variables, "objective": {"sense": "min", "coefficients": obj, "constant": 0}, "constraints": constraints}
