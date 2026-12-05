def build_model():
    cust_rows = read_csv("data/customers.csv")
    fac_rows = read_csv("data/facilities.csv")
    params = {r["parameter"]: float(r["value"]) for r in read_csv("data/parameters.csv")}
    alpha = params["cost_per_mile"]

    I = [r["customer"] for r in cust_rows]
    J = [r["facility"] for r in fac_rows]
    cx = {r["customer"]: float(r["x_coord"]) for r in cust_rows}
    cy = {r["customer"]: float(r["y_coord"]) for r in cust_rows}
    fx = {r["facility"]: float(r["x_coord"]) for r in fac_rows}
    fy = {r["facility"]: float(r["y_coord"]) for r in fac_rows}
    f_cost = {r["facility"]: float(r["setup_cost"]) for r in fac_rows}

    ship_cost = {}
    for i in I:
        for j in J:
            dx = cx[i] - fx[j]
            dy = cy[i] - fy[j]
            ship_cost[(i, j)] = alpha * ((dx * dx + dy * dy) ** 0.5)

    variables = [{"name": f"select[{j}]", "type": "binary", "lb": 0, "ub": 1} for j in J]
    variables += [{"name": f"assign[{i},{j}]", "type": "continuous", "lb": 0, "ub": 1} for i in I for j in J]

    obj_coefs = {f"select[{j}]": f_cost[j] for j in J}
    for i in I:
        for j in J:
            obj_coefs[f"assign[{i},{j}]"] = ship_cost[(i, j)]
    objective = {"sense": "min", "coefficients": obj_coefs, "constant": 0}

    constraints = []
    for i in I:
        for j in J:
            constraints.append({
                "name": f"setup2ship[{i},{j}]",
                "coefficients": {f"assign[{i},{j}]": 1, f"select[{j}]": -1},
                "sense": "<=",
                "rhs": 0,
            })
    for i in I:
        constraints.append({
            "name": f"demand[{i}]",
            "coefficients": {f"assign[{i},{j}]": 1 for j in J},
            "sense": "=",
            "rhs": 1,
        })

    return {"variables": variables, "objective": objective, "constraints": constraints}
