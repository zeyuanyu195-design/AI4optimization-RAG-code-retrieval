def build_model():
    per = read_csv("data/periods.csv")
    par = {r["parameter"]: float(r["value"]) for r in read_csv("data/parameters.csv")}

    T = [r["period"] for r in per]
    d = {r["period"]: float(r["demand"]) for r in per}
    i0 = par["initial_inventory"]
    c = par["setup_cost"]
    h_pos = par["holding_cost"]
    h_neg = par["shortage_cost"]
    P = par["max_production"]

    y = {t: f"y[{t}]" for t in T}
    x = {t: f"x[{t}]" for t in T}
    inv = {t: f"i[{t}]" for t in T}
    ip = {t: f"i_pos[{t}]" for t in T}
    im = {t: f"i_neg[{t}]" for t in T}

    variables = [{"name": y[t], "type": "binary", "lb": 0, "ub": 1} for t in T]
    variables += [{"name": x[t], "type": "continuous", "lb": 0, "ub": None} for t in T]
    variables += [{"name": inv[t], "type": "continuous", "lb": None, "ub": None} for t in T]
    variables += [{"name": ip[t], "type": "continuous", "lb": 0, "ub": None} for t in T]
    variables += [{"name": im[t], "type": "continuous", "lb": 0, "ub": None} for t in T]

    objective = {
        "sense": "min",
        "coefficients": {**{y[t]: c for t in T}, **{ip[t]: h_pos for t in T}, **{im[t]: h_neg for t in T}},
        "constant": 0,
    }

    constraints = []
    for k, t in enumerate(T):
        if k == 0:
            constraints.append({"name": f"inv[{t}]", "coefficients": {inv[t]: 1, x[t]: -1}, "sense": "=", "rhs": i0 - d[t]})
        else:
            constraints.append({"name": f"inv[{t}]", "coefficients": {inv[t]: 1, inv[T[k - 1]]: -1, x[t]: -1}, "sense": "=", "rhs": -d[t]})
        constraints.append({"name": f"split[{t}]", "coefficients": {inv[t]: 1, ip[t]: -1, im[t]: 1}, "sense": "=", "rhs": 0})
        constraints.append({"name": f"cap[{t}]", "coefficients": {x[t]: 1, y[t]: -P}, "sense": "<=", "rhs": 0})

    return {"variables": variables, "objective": objective, "constraints": constraints}
