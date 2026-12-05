def build_model():
    cust = read_csv("data/customers.csv")
    fac = read_csv("data/facilities.csv")
    sc = read_csv("data/shipping_costs.csv")

    I = [r["customer"] for r in cust]
    J = [r["facility"] for r in fac]
    d = {r["customer"]: float(r["demand"]) for r in cust}
    M = {r["facility"]: float(r["capacity"]) for r in fac}
    f = {r["facility"]: float(r["fixed_cost"]) for r in fac}
    c = {(r["customer"], r["facility"]): float(r["unit_cost"]) for r in sc}

    y = {j: f"y[{j}]" for j in J}
    x = {(i, j): f"x[{i},{j}]" for i in I for j in J}

    variables = [{"name": y[j], "type": "binary", "lb": 0, "ub": 1} for j in J]
    variables += [{"name": x[i, j], "type": "continuous", "lb": 0, "ub": None} for i in I for j in J]

    obj = {y[j]: f[j] for j in J}
    for i in I:
        for j in J:
            obj[x[i, j]] = c[i, j]
    objective = {"sense": "min", "coefficients": obj, "constant": 0}

    constraints = []
    for i in I:
        constraints.append({"name": f"dem[{i}]", "coefficients": {x[i, j]: 1 for j in J}, "sense": "=", "rhs": d[i]})
    for j in J:
        co = {x[i, j]: 1 for i in I}
        co[y[j]] = -M[j]
        constraints.append({"name": f"cap[{j}]", "coefficients": co, "sense": "<=", "rhs": 0})
    for i in I:
        for j in J:
            constraints.append({"name": f"strong[{i},{j}]", "coefficients": {x[i, j]: 1, y[j]: -d[i]}, "sense": "<=", "rhs": 0})

    return {"variables": variables, "objective": objective, "constraints": constraints}
