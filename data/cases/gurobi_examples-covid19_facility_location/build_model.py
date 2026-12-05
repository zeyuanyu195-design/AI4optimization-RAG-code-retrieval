def build_model():
    counties = read_csv("data/counties.csv")
    existing = read_csv("data/existing_facilities.csv")
    temporary = read_csv("data/temporary_facilities.csv")
    par = {r["parameter"]: float(r["value"]) for r in read_csv("data/parameters.csv")}
    dcost = par["driving_cost_per_10_miles"]
    tfcost = par["temp_facility_cost"]
    big_m = par["extra_capacity_penalty"]

    C = [r["county"] for r in counties]
    E = [r["facility"] for r in existing]
    T = [r["facility"] for r in temporary]
    F = E + T

    c_xy = {r["county"]: (float(r["x_coord"]), float(r["y_coord"])) for r in counties}
    dem = {r["county"]: float(r["demand"]) for r in counties}
    f_xy = {r["facility"]: (float(r["x_coord"]), float(r["y_coord"])) for r in existing + temporary}
    cap = {r["facility"]: float(r["capacity"]) for r in existing + temporary}

    y = {t: f"y[{t}]" for t in T}
    x = {(c, f): f"x[{c},{f}]" for c in C for f in F}
    z = {t: f"z[{t}]" for t in T}

    variables = [{"name": y[t], "type": "binary", "lb": 0, "ub": 1} for t in T]
    variables += [{"name": x[c, f], "type": "continuous", "lb": 0, "ub": None} for c in C for f in F]
    variables += [{"name": z[t], "type": "continuous", "lb": 0, "ub": None} for t in T]

    obj = {}
    for c in C:
        cx, cy = c_xy[c]
        for f in F:
            fx, fy = f_xy[f]
            dist = ((cx - fx) ** 2 + (cy - fy) ** 2) ** 0.5
            obj[x[c, f]] = dcost * dist
    for t in T:
        obj[y[t]] = tfcost
        obj[z[t]] = big_m

    constraints = []
    for c in C:
        constraints.append({"name": f"demand[{c}]", "coefficients": {x[c, f]: 1.0 for f in F}, "sense": "=", "rhs": dem[c]})
    for e in E:
        constraints.append({"name": f"existing_cap[{e}]", "coefficients": {x[c, e]: 1.0 for c in C}, "sense": "<=", "rhs": cap[e]})
    for t in T:
        coef = {x[c, t]: 1.0 for c in C}
        coef[y[t]] = -cap[t]
        coef[z[t]] = -1.0
        constraints.append({"name": f"temp_cap[{t}]", "coefficients": coef, "sense": "<=", "rhs": 0.0})

    return {"variables": variables, "objective": {"sense": "min", "coefficients": obj, "constant": 0.0}, "constraints": constraints}
