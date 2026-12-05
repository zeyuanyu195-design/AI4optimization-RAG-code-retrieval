def build_model():
    drows = read_csv("data/demands.csv")
    par = {r["parameter"]: float(r["value"]) for r in read_csv("data/parameters.csv")}
    T = [int(r["period"]) for r in drows]
    T0 = [0] + T
    dem = {int(r["period"]): float(r["demand"]) for r in drows}
    creg, cap, cext = par["regular_cost"], par["capacity"], par["extra_cost"]
    s0, h = par["initial_inventory"], par["inventory_cost"]

    b = {t: f"boat[{t}]" for t in T}
    s = {t: f"inv[{t}]" for t in T0}
    y = {t: f"pwcost[{t}]" for t in T}

    V = [{"name": b[t], "type": "continuous", "lb": 0, "ub": None} for t in T]
    V += [{"name": s[t], "type": "continuous", "lb": 0, "ub": None} for t in T0]
    V += [{"name": y[t], "type": "continuous", "lb": 0, "ub": None} for t in T]

    obj = {**{y[t]: 1.0 for t in T}, **{s[t]: h for t in T}}
    C = [{"name": "init_inv", "coefficients": {s[0]: 1}, "sense": "=", "rhs": s0}]
    for i, t in enumerate(T):
        sp = T0[i]
        C.append({"name": f"bal[{t}]", "coefficients": {b[t]: 1, s[sp]: 1, s[t]: -1}, "sense": "=", "rhs": dem[t]})
        C.append({"name": f"pw_reg[{t}]", "coefficients": {y[t]: 1, b[t]: -creg}, "sense": ">=", "rhs": 0})
        C.append({"name": f"pw_ext[{t}]", "coefficients": {y[t]: 1, b[t]: -cext}, "sense": ">=", "rhs": cap * (creg - cext)})

    return {"variables": V, "objective": {"sense": "min", "coefficients": obj, "constant": 0}, "constraints": C}
