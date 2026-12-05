def build_model():
    blocks = read_csv("data/demand_blocks.csv")
    gens = read_csv("data/generator_types.csv")
    params = {r["parameter"]: float(r["value"]) for r in read_csv("data/parameters.csv")}
    rho = params["spinning_reserve_factor"]
    T = [r["block"] for r in blocks]
    G = [r["generator_type"] for r in gens]
    dem = {r["block"]: float(r["demand_thousand_mw"]) for r in blocks}
    dur = {r["block"]: float(r["duration_hours"]) for r in blocks}
    gd = {r["generator_type"]: r for r in gens}
    mn = {g: float(gd[g]["min_output_thousand_mw"]) for g in G}
    mx = {g: float(gd[g]["max_output_thousand_mw"]) for g in G}
    cmin = {g: float(gd[g]["cost_at_min_per_hour"]) for g in G}
    cinc = {g: float(gd[g]["extra_cost_per_mw_hour"]) for g in G}
    cst = {g: float(gd[g]["startup_cost"]) for g in G}
    num = {g: float(gd[g]["units_available"]) for g in G}
    prev = {T[k]: T[k - 1] for k in range(len(T))}  # cyclic: T[-1] precedes T[0]

    variables = []
    obj = {}
    for g in G:
        for t in T:
            x, n, s = f"x[{g},{t}]", f"n[{g},{t}]", f"s[{g},{t}]"
            variables.append({"name": x, "type": "continuous", "lb": None, "ub": None})
            variables.append({"name": n, "type": "integer", "lb": 0, "ub": num[g]})
            variables.append({"name": s, "type": "continuous", "lb": 0, "ub": None})
            obj[x] = 1000.0 * dur[t] * cinc[g]
            obj[n] = dur[t] * cmin[g] - 1000.0 * dur[t] * cinc[g] * mn[g]
            obj[s] = cst[g]
    constraints = []
    for t in T:
        constraints.append({"name": f"pow[{t}]", "coefficients": {f"x[{g},{t}]": 1 for g in G}, "sense": ">=", "rhs": dem[t]})
        constraints.append({"name": f"res[{t}]", "coefficients": {f"n[{g},{t}]": mx[g] for g in G}, "sense": ">=", "rhs": rho * dem[t]})
    for g in G:
        for t in T:
            n, x = f"n[{g},{t}]", f"x[{g},{t}]"
            constraints.append({"name": f"st[{g},{t}]", "coefficients": {f"s[{g},{t}]": 1, n: -1, f"n[{g},{prev[t]}]": 1}, "sense": ">=", "rhs": 0})
            constraints.append({"name": f"minu[{g},{t}]", "coefficients": {x: 1, n: -mn[g]}, "sense": ">=", "rhs": 0})
            constraints.append({"name": f"maxu[{g},{t}]", "coefficients": {x: 1, n: -mx[g]}, "sense": "<=", "rhs": 0})
    return {"variables": variables, "objective": {"sense": "min", "coefficients": obj, "constant": 0}, "constraints": constraints}
