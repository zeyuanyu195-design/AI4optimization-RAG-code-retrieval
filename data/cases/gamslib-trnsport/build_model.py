def build_model():
    plants = read_csv("data/plants.csv")
    markets = read_csv("data/markets.csv")
    dist_rows = read_csv("data/distances.csv")
    params = {r["parameter"]: float(r["value"]) for r in read_csv("data/parameters.csv")}
    freight = params["freight_per_case_per_thousand_miles"]
    I = [r["plant"] for r in plants]
    J = [r["market"] for r in markets]
    cap = {r["plant"]: float(r["capacity"]) for r in plants}
    dem = {r["market"]: float(r["demand"]) for r in markets}
    cost = {(r["plant"], r["market"]): freight * float(r["distance_thousand_miles"]) / 1000.0 for r in dist_rows}
    x = {(i, j): f"x[{i},{j}]" for i in I for j in J}

    variables = [{"name": x[i, j], "type": "continuous", "lb": 0, "ub": None} for i in I for j in J]
    objective = {"sense": "min", "coefficients": {x[i, j]: cost[(i, j)] for i in I for j in J}, "constant": 0}
    constraints = []
    for i in I:
        constraints.append({"name": f"supply[{i}]", "coefficients": {x[i, j]: 1 for j in J}, "sense": "<=", "rhs": cap[i]})
    for j in J:
        constraints.append({"name": f"demand[{j}]", "coefficients": {x[i, j]: 1 for i in I}, "sense": ">=", "rhs": dem[j]})
    return {"variables": variables, "objective": objective, "constraints": constraints}
