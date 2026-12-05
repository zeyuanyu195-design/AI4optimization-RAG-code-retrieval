def build_model():
    par = {r["parameter"]: float(r["value"]) for r in read_csv("data/parameters.csv")}
    margin = par["burrito_price"] - par["ingredient_cost"]
    truck_cost = par["truck_cost"]

    T = [r["index"] for r in read_csv("data/round1-day1_truck_node_data.csv")]
    B = [r["index"] for r in read_csv("data/round1-day1_demand_node_data.csv")]

    pairs = []
    sdem = {}
    by_b = {b: [] for b in B}
    for r in read_csv("data/round1-day1_demand_truck_data.csv"):
        sd = float(r["scaled_demand"])
        if sd > 0.0:
            b, t = r["demand_node_index"], r["truck_node_index"]
            pairs.append((b, t))
            sdem[b, t] = sd
            by_b[b].append(t)

    x = {t: f"x_placed[{t}]" for t in T}
    y = {(b, t): f"y_served[{b},{t}]" for (b, t) in pairs}

    variables = [{"name": x[t], "type": "binary", "lb": 0, "ub": 1} for t in T]
    variables += [{"name": y[b, t], "type": "binary", "lb": 0, "ub": 1} for (b, t) in pairs]

    obj = {x[t]: -truck_cost for t in T}
    for (b, t) in pairs:
        obj[y[b, t]] = margin * sdem[b, t]

    cons = []
    for (b, t) in pairs:
        cons.append({"name": f"open[{b},{t}]", "coefficients": {y[b, t]: 1.0, x[t]: -1.0}, "sense": "<=", "rhs": 0.0})
    for b in B:
        cons.append({"name": f"one_truck[{b}]", "coefficients": {y[b, t]: 1.0 for t in by_b[b]}, "sense": "<=", "rhs": 1.0})

    return {"variables": variables, "objective": {"sense": "max", "coefficients": obj, "constant": 0.0}, "constraints": cons}
