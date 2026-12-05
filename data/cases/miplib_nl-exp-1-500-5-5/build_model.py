def build_model():
    par = read_json("data/instance.json")["parameters"]
    np, nt = int(par["num_products"]), int(par["num_periods"])
    P, T = list(range(1, np + 1)), list(range(1, nt + 1))
    cap = {i: float(par["capacities"][i - 1]) for i in P}

    dem = {(int(r["product_id"]), int(r["period"])): float(r["demand"]) for r in read_csv("data/demand.csv")}
    pc, sc, hc, bc = {}, {}, {}, {}
    for r in read_csv("data/costs.csv"):
        k = (int(r["product_id"]), int(r["period"]))
        pc[k], sc[k], hc[k], bc[k] = float(r["production_cost"]), float(r["setup_cost"]), float(r["holding_cost"]), float(r["backlog_cost"])

    x = {(i, t): f"x[{i},{t}]" for i in P for t in T}
    y = {(i, t): f"y[{i},{t}]" for i in P for t in T}
    inv = {(i, t): f"inv[{i},{t}]" for i in P for t in T}
    back = {(i, t): f"back[{i},{t}]" for i in P for t in T}

    variables = (
        [{"name": x[i, t], "type": "continuous", "lb": 0, "ub": None} for i in P for t in T]
        + [{"name": y[i, t], "type": "binary", "lb": 0, "ub": 1} for i in P for t in T]
        + [{"name": inv[i, t], "type": "continuous", "lb": 0, "ub": None} for i in P for t in T]
        + [{"name": back[i, t], "type": "continuous", "lb": 0, "ub": None} for i in P for t in T]
    )

    obj = {}
    for i in P:
        for t in T:
            obj[x[i, t]] = pc[i, t]
            obj[y[i, t]] = sc[i, t]
            obj[inv[i, t]] = hc[i, t]
            obj[back[i, t]] = bc[i, t]

    constraints = []
    for i in P:
        for t in T:
            co = {x[i, t]: 1.0, inv[i, t]: -1.0, back[i, t]: 1.0}
            if t > 1:
                co[inv[i, t - 1]] = 1.0
                co[back[i, t - 1]] = -1.0
            constraints.append({"name": f"balance_{i}_{t}", "coefficients": co, "sense": "=", "rhs": dem[i, t]})
            constraints.append({"name": f"cap_{i}_{t}", "coefficients": {x[i, t]: 1.0, y[i, t]: -cap[i]}, "sense": "<=", "rhs": 0.0})
    for t in T:
        constraints.append({"name": f"single_machine_{t}", "coefficients": {y[i, t]: 1.0 for i in P}, "sense": "<=", "rhs": 1.0})
    for i in P:
        constraints.append({"name": f"final_inv_{i}", "coefficients": {inv[i, nt]: 1.0}, "sense": "=", "rhs": 0.0})
        constraints.append({"name": f"final_back_{i}", "coefficients": {back[i, nt]: 1.0}, "sense": "=", "rhs": 0.0})

    return {"variables": variables, "objective": {"sense": "min", "coefficients": obj, "constant": 0.0}, "constraints": constraints}
