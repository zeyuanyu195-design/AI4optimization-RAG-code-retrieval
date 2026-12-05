def build_model():
    gen_rows = read_csv("data/generators.csv")
    params = {r["parameter"]: float(r["value"]) for r in read_csv("data/parameters.csv")}
    demand = params["demand_forecast"]
    wind_max = params["wind_forecast"]
    wind_cost = params["wind_variable_cost"]

    I = [r["generator"] for r in gen_rows]
    gmin = {r["generator"]: float(r["min_output"]) for r in gen_rows}
    gmax = {r["generator"]: float(r["max_output"]) for r in gen_rows}
    fcost = {r["generator"]: float(r["fixed_cost"]) for r in gen_rows}
    vcost = {r["generator"]: float(r["variable_cost"]) for r in gen_rows}

    g = {i: f"g[{i}]" for i in I}
    u = {i: f"u[{i}]" for i in I}

    variables = [{"name": g[i], "type": "continuous", "lb": 0, "ub": gmax[i]} for i in I]
    variables.append({"name": "w", "type": "continuous", "lb": 0, "ub": wind_max})
    variables += [{"name": u[i], "type": "binary", "lb": 0, "ub": 1} for i in I]

    obj_coef = {"w": wind_cost}
    for i in I:
        obj_coef[g[i]] = vcost[i]
        obj_coef[u[i]] = fcost[i]
    objective = {"sense": "min", "coefficients": obj_coef, "constant": 0}

    bal = {g[i]: 1 for i in I}
    bal["w"] = 1
    constraints = [{"name": "power_balance", "coefficients": bal, "sense": "=", "rhs": demand}]
    for i in I:
        constraints.append({"name": f"max_output[{i}]", "coefficients": {g[i]: 1, u[i]: -gmax[i]}, "sense": "<=", "rhs": 0})
        constraints.append({"name": f"min_output[{i}]", "coefficients": {g[i]: 1, u[i]: -gmin[i]}, "sense": ">=", "rhs": 0})
    return {"variables": variables, "objective": objective, "constraints": constraints}
