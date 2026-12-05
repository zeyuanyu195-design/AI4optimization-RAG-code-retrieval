def build_model():
    crops = read_csv("data/crops.csv")
    months = read_csv("data/months.csv")
    land_rows = read_csv("data/land_requirements.csv")
    lab_rows = read_csv("data/labor_requirements.csv")
    params = {r["parameter"]: float(r["value"]) for r in read_csv("data/parameters.csv")}

    C = [r["crop"] for r in crops]
    T = [r["month"] for r in months]
    yld = {r["crop"]: float(r["yield_tons_per_ha"]) for r in crops}
    pr = {r["crop"]: float(r["price_per_ton"]) for r in crops}
    mc = {r["crop"]: float(r["misc_cost_per_ha"]) for r in crops}
    lr = {(r["month"], r["crop"]): float(r["land_req"]) for r in land_rows}
    lb = {(r["month"], r["crop"]): float(r["labor_req"]) for r in lab_rows}

    xcrop = {c: f"xcrop[{c}]" for c in C}
    flab = {t: f"flab[{t}]" for t in T}
    fout = {t: f"fout[{t}]" for t in T}
    tlab = {t: f"tlab[{t}]" for t in T}

    all_names = list(xcrop.values()) + list(flab.values()) + list(fout.values()) + list(tlab.values())
    variables = [{"name": nm, "type": "continuous", "lb": 0.0, "ub": None} for nm in all_names]

    obj = {xcrop[c]: yld[c] * pr[c] - mc[c] for c in C}
    for t in T:
        obj[fout[t]] = params["owage"]
        obj[tlab[t]] = -params["twage"]

    constraints = []
    for t in T:
        co_land = {xcrop[c]: lr[t, c] for c in C if (t, c) in lr}
        constraints.append({"name": f"landbal[{t}]", "coefficients": co_land, "sense": "<=", "rhs": params["land"]})
        co_lab = {xcrop[c]: lb[t, c] for c in C if (t, c) in lb}
        co_lab[flab[t]] = -1.0
        co_lab[tlab[t]] = -1.0
        constraints.append({"name": f"laborbal[{t}]", "coefficients": co_lab, "sense": "<=", "rhs": 0.0})
        constraints.append({"name": f"flabor[{t}]", "coefficients": {flab[t]: 1.0, fout[t]: 1.0}, "sense": "=", "rhs": params["famlab"]})

    return {"variables": variables, "objective": {"sense": "max", "coefficients": obj, "constant": 0.0}, "constraints": constraints}
