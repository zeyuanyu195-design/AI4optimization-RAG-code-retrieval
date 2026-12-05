def build_model():
    cost_rows = read_csv("data/costs.csv")
    customers = read_csv("data/customers.csv")
    params = {r["parameter"]: float(r["value"]) for r in read_csv("data/parameters.csv")}
    p = params["num_facilities_to_open"]
    N = [r["customer"] for r in customers]
    dem = {r["customer"]: float(r["demand"]) for r in customers}
    M = []
    for r in cost_rows:
        if r["location"] not in M:
            M.append(r["location"])
    c = {(r["location"], r["customer"]): float(r["unit_cost"]) for r in cost_rows}
    x = {(i, j): f"x[{i},{j}]" for i in M for j in N}
    y = {i: f"y[{i}]" for i in M}

    variables = [{"name": x[i, j], "type": "continuous", "lb": 0, "ub": 1} for i in M for j in N]
    variables += [{"name": y[i], "type": "binary", "lb": 0, "ub": 1} for i in M]
    objective = {"sense": "min", "coefficients": {x[i, j]: dem[j] * c[(i, j)] for i in M for j in N}, "constant": 0}
    constraints = []
    for j in N:
        constraints.append({"name": f"demand[{j}]", "coefficients": {x[i, j]: 1 for i in M}, "sense": "=", "rhs": 1})
    constraints.append({"name": "facilities", "coefficients": {y[i]: 1 for i in M}, "sense": "=", "rhs": p})
    for i in M:
        for j in N:
            constraints.append({"name": f"openfac[{i},{j}]", "coefficients": {x[i, j]: 1, y[i]: -1}, "sense": "<=", "rhs": 0})
    return {"variables": variables, "objective": objective, "constraints": constraints}
