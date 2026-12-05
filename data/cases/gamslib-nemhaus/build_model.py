def build_model():
    act_rows = read_csv("data/activities.csv")
    fac_rows = read_csv("data/facilities.csv")
    cost_rows = read_csv("data/interaction_costs.csv")

    I = [r["activity"] for r in act_rows]
    J = [r["facility"] for r in fac_rows]
    pos = {a: idx for idx, a in enumerate(I)}
    a = {}
    for r in cost_rows:
        i, k, val = r["activity_1"], r["activity_2"], float(r["cost"])
        if pos[i] < pos[k] and val > 0:
            a[i, k] = val
    P = list(a.keys())

    xb = {(i, j): f"xb[{i},{j}]" for i in I for j in J}
    y = {(i, j, k): f"y[{i},{j},{k}]" for i, k in P for j in J}

    variables = [{"name": xb[i, j], "type": "binary", "lb": 0, "ub": 1} for i in I for j in J]
    variables.extend([{"name": y[i, j, k], "type": "continuous", "lb": 0, "ub": None} for i, k in P for j in J])

    obj = {y[i, j, k]: a[i, k] for i, k in P for j in J}
    constraints = []
    for i in I:
        constraints.append({"name": f"bsch[{i}]", "coefficients": {xb[i, j]: 1.0 for j in J}, "sense": "=", "rhs": 1.0})
    for i, k in P:
        for j in J:
            constraints.append({"name": f"ydef[{i},{j},{k}]", "coefficients": {y[i, j, k]: 1.0, xb[i, j]: -1.0, xb[k, j]: -1.0}, "sense": ">=", "rhs": -1.0})

    return {"variables": variables, "objective": {"sense": "min", "coefficients": obj, "constant": 0.0}, "constraints": constraints}
