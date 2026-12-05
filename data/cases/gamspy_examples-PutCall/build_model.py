def build_model():
    assets = [r["asset"] for r in read_csv("data/assets.csv")]
    scen_rows = read_csv("data/scenarios.csv")
    scenarios = [r["scenario"] for r in scen_rows]
    target = {r["scenario"]: float(r["target_index"]) for r in scen_rows}
    ret = {(r["asset"], r["scenario"]): float(r["asset_return"]) for r in read_csv("data/asset_returns.csv")}
    par = {r["parameter"]: float(r["value"]) for r in read_csv("data/parameters.csv")}

    budget = par["budget"]
    omega = par["omega"]
    lo, hi = par["min_holding"], par["max_holding"]
    pr = 1.0 / len(scenarios)

    x = {i: f"x[{i}]" for i in assets}
    ypos = {l: f"yPos[{l}]" for l in scenarios}
    yneg = {l: f"yNeg[{l}]" for l in scenarios}

    variables = [{"name": x[i], "type": "continuous", "lb": lo, "ub": hi} for i in assets]
    variables.extend([{"name": ypos[l], "type": "continuous", "lb": 0.0, "ub": None} for l in scenarios])
    variables.extend([{"name": yneg[l], "type": "continuous", "lb": 0.0, "ub": None} for l in scenarios])

    obj = {ypos[l]: pr for l in scenarios}
    constraints = [
        {"name": "BudgetCon", "coefficients": {x[i]: 1.0 for i in assets}, "sense": "=", "rhs": budget},
        {"name": "PutCon", "coefficients": {yneg[l]: pr for l in scenarios}, "sense": "<=", "rhs": omega},
    ]
    for l in scenarios:
        tl = target[l]
        co = {x[i]: (1.0 + ret[i, l]) - tl for i in assets}
        co[ypos[l]] = -1.0
        co[yneg[l]] = 1.0
        constraints.append({"name": f"TargetDevDef[{l}]", "coefficients": co, "sense": "=", "rhs": 0.0})

    return {
        "variables": variables,
        "objective": {"sense": "max", "coefficients": obj, "constant": 0.0},
        "constraints": constraints,
    }
