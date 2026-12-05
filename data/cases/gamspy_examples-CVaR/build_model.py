def build_model():
    I = [r["asset"] for r in read_csv("data/assets.csv")]
    sc_rows = read_csv("data/scenarios.csv")
    L = [r["scenario"] for r in sc_rows]
    t_idx = {r["scenario"]: float(r["target_index"]) for r in sc_rows}
    ret = {(r["asset"], r["scenario"]): float(r["return_rate"]) for r in read_csv("data/asset_returns.csv")}
    par = {r["parameter"]: float(r["value"]) for r in read_csv("data/parameters.csv")}

    B, alpha = par["budget"], par["alpha"]
    flag = int(round(par["loss_flag"]))
    pr = 1.0 / len(L)
    P = {(i, l): 1.0 + ret.get((i, l), 0.0) for i in I for l in L}
    EP = {i: sum(pr * P[i, l] for l in L) for i in I}
    mu_min, mu_max = min(EP.values()), max(EP.values())
    mu_target = mu_min + par["frontier_step"] * (mu_max - mu_min) / par["frontier_intervals"]

    x = {i: f"x[{i}]" for i in I}
    vd = {l: f"VaRDev[{l}]" for l in L}
    ls = {l: f"Losses[{l}]" for l in L}

    variables = [{"name": x[i], "type": "continuous", "lb": 0, "ub": None} for i in I]
    variables += [{"name": vd[l], "type": "continuous", "lb": 0, "ub": None} for l in L]
    variables.append({"name": "VaR", "type": "continuous", "lb": None, "ub": None})
    variables += [{"name": ls[l], "type": "continuous", "lb": None, "ub": None} for l in L]

    obj_coeff = {"VaR": 1.0}
    scale = pr / (1.0 - alpha)
    for l in L:
        obj_coeff[vd[l]] = scale

    constraints = [
        {"name": "BudgetCon", "coefficients": {x[i]: 1.0 for i in I}, "sense": "=", "rhs": B},
        {"name": "ReturnCon", "coefficients": {x[i]: EP[i] for i in I}, "sense": ">=", "rhs": mu_target * B},
    ]
    for l in L:
        if flag == 1:
            co = {ls[l]: 1.0, **{x[i]: P[i, l] for i in I}}
            rhs = B
        elif flag == 2:
            co = {ls[l]: 1.0, **{x[i]: P[i, l] for i in I}}
            rhs = t_idx[l] * B
        else:
            co = {ls[l]: 1.0, **{x[i]: P[i, l] - EP[i] for i in I}}
            rhs = 0.0
        constraints.append({"name": f"LossDef[{l}]", "coefficients": co, "sense": "=", "rhs": rhs})
        constraints.append({"name": f"VaRDevCon[{l}]", "coefficients": {vd[l]: 1.0, ls[l]: -1.0, "VaR": 1.0}, "sense": ">=", "rhs": 0.0})

    return {
        "variables": variables,
        "objective": {"sense": "min", "coefficients": obj_coeff, "constant": 0.0},
        "constraints": constraints,
    }
