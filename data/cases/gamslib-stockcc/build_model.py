def build_model():
    items = read_csv("data/items.csv")
    opts = read_csv("data/order_frequencies.csv")
    params = {r["parameter"]: float(r["value"]) for r in read_csv("data/parameters.csv")}
    N = [r["item"] for r in items]
    M = [r["option"] for r in opts]
    dv = {r["item"]: float(r["demand_value_rate"]) for r in items}
    Y = {r["option"]: float(r["orders"]) for r in opts}
    ymin = min(Y.values())
    ymax = max(Y.values())
    k = params["cycle_stock_factor"]
    z = {(n, m): f"z[{n},{m}]" for n in N for m in M}
    x = {n: f"x[{n}]" for n in N}

    variables = [{"name": x[n], "type": "continuous", "lb": ymin, "ub": ymax} for n in N]
    variables += [{"name": z[n, m], "type": "binary", "lb": 0, "ub": 1} for n in N for m in M]
    objective = {"sense": "min", "coefficients": {z[n, m]: k * dv[n] / Y[m] for n in N for m in M}, "constant": 0}
    constraints = [{"name": "capacity", "coefficients": {x[n]: 1 for n in N}, "sense": "<=",
                    "rhs": params["replenishment_multiplier"] * params["max_replenishments"]}]
    for n in N:
        coefs = {z[n, m]: Y[m] for m in M}
        coefs[x[n]] = -1
        constraints.append({"name": f"defx[{n}]", "coefficients": coefs, "sense": "=", "rhs": 0})
        constraints.append({"name": f"choose_one[{n}]", "coefficients": {z[n, m]: 1 for m in M}, "sense": "=", "rhs": 1})
    return {"variables": variables, "objective": objective, "constraints": constraints}
