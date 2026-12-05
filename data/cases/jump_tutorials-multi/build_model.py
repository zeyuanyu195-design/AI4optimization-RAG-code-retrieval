def build_model():
    loc_rows = read_csv("data/locations.csv")
    prod_rows = read_csv("data/products.csv")
    sup_rows = read_csv("data/supply.csv")
    dem_rows = read_csv("data/demand.csv")
    cost_rows = read_csv("data/cost.csv")
    params = {r["parameter"]: float(r["value"]) for r in read_csv("data/parameters.csv")}
    max_flow = params["max_route_flow"]

    O = [r["location"] for r in loc_rows if r["type"] == "origin"]
    D = [r["location"] for r in loc_rows if r["type"] == "destination"]
    P = [r["product"] for r in prod_rows]
    cost = {(r["origin"], r["destination"], r["product"]): float(r["cost"]) for r in cost_rows}
    x = {(i, j, k): f"x[{i},{j},{k}]" for i in O for j in D for k in P}

    variables = [{"name": x[i, j, k], "type": "continuous", "lb": 0, "ub": None} for i in O for j in D for k in P]
    objective = {"sense": "min", "coefficients": {x[k]: cost[k] for k in cost}, "constant": 0}
    constraints = []
    for r in sup_rows:
        i, k = r["origin"], r["product"]
        constraints.append({"name": f"supply[{i},{k}]", "coefficients": {x[i, j, k]: 1 for j in D}, "sense": "<=", "rhs": float(r["supply"])})
    for r in dem_rows:
        j, k = r["destination"], r["product"]
        constraints.append({"name": f"demand[{j},{k}]", "coefficients": {x[i, j, k]: 1 for i in O}, "sense": "=", "rhs": float(r["demand"])})
    for i in O:
        for j in D:
            constraints.append({"name": f"route_cap[{i},{j}]", "coefficients": {x[i, j, k]: 1 for k in P}, "sense": "<=", "rhs": max_flow})
    return {"variables": variables, "objective": objective, "constraints": constraints}
