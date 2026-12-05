def build_model():
    fac_rows = read_csv("data/factories.csv")
    dem_rows = read_csv("data/demand.csv")
    params = {r["parameter"]: float(r["value"]) for r in read_csv("data/parameters.csv")}
    penalty = params["unmet_demand_penalty_per_unit"]
    M = [r["month"] for r in dem_rows]
    dem = {r["month"]: float(r["demand"]) for r in dem_rows}
    F = []
    for r in fac_rows:
        if r["factory"] not in F:
            F.append(r["factory"])
    z = {(r["month"], r["factory"]): f"status[{r['month']},{r['factory']}]" for r in fac_rows}
    x = {(r["month"], r["factory"]): f"production[{r['month']},{r['factory']}]" for r in fac_rows}
    u = {m: f"unmet_demand[{m}]" for m in M}

    variables = [{"name": z[k], "type": "binary", "lb": 0, "ub": 1} for k in z]
    variables += [{"name": x[k], "type": "integer", "lb": None, "ub": None} for k in x]
    variables += [{"name": u[m], "type": "continuous", "lb": 0, "ub": None} for m in M]
    coef = {u[m]: penalty for m in M}
    constraints = []
    for r in fac_rows:
        k = (r["month"], r["factory"])
        coef[z[k]] = float(r["fixed_cost"])
        coef[x[k]] = float(r["variable_cost"])
        constraints.append({"name": f"max_prod[{k[0]},{k[1]}]", "coefficients": {x[k]: 1, z[k]: -float(r["max_production"])}, "sense": "<=", "rhs": 0})
        constraints.append({"name": f"min_prod[{k[0]},{k[1]}]", "coefficients": {x[k]: 1, z[k]: -float(r["min_production"])}, "sense": ">=", "rhs": 0})
    for m in M:
        c = {x[(m, f)]: 1 for f in F if (m, f) in x}
        c[u[m]] = 1
        constraints.append({"name": f"demand[{m}]", "coefficients": c, "sense": "=", "rhs": dem[m]})
    objective = {"sense": "min", "coefficients": coef, "constant": 0}
    return {"variables": variables, "objective": objective, "constraints": constraints}
