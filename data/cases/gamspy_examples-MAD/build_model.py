def build_model():
    I = [r[0] for r in read_csv_rows("data/assets.csv")[1:]]
    L = [r[0] for r in read_csv_rows("data/scenarios.csv")[1:]]
    par = {k: float(v) for k, v in read_csv_rows("data/parameters.csv")[1:]}
    B = par["budget"]

    P = {(i, l): 1.0 for i in I for l in L}
    for i, l, rv in read_csv_rows("data/asset_returns.csv")[1:]:
        P[i, l] = 1.0 + float(rv)

    pr = 1.0 / len(L)
    ep = {i: sum(pr * P[i, l] for l in L) for i in I}
    mu_min = min(ep[i] for i in I)
    mu_max = max(ep[i] for i in I)
    mu_target = mu_min + (par["frontier_step"] / par["frontier_divisions"]) * (mu_max - mu_min)

    x = {i: f"x[{i}]" for i in I}
    y = {l: f"y[{l}]" for l in L}

    variables = [{"name": x[i], "type": "continuous", "lb": 0, "ub": None} for i in I]
    variables += [{"name": y[l], "type": "continuous", "lb": 0, "ub": None} for l in L]

    constraints = [
        {"name": "BudgetCon", "coefficients": {x[i]: 1.0 for i in I}, "sense": "=", "rhs": B},
        {"name": "ReturnCon", "coefficients": {x[i]: ep[i] for i in I}, "sense": ">=", "rhs": mu_target * B},
    ]
    for l in L:
        cp = {y[l]: 1.0}
        cn = {y[l]: 1.0}
        for i in I:
            d = P[i, l] - ep[i]
            cp[x[i]] = -d
            cn[x[i]] = d
        constraints.append({"name": f"yPosDef[{l}]", "coefficients": cp, "sense": ">=", "rhs": 0.0})
        constraints.append({"name": f"yNegDef[{l}]", "coefficients": cn, "sense": ">=", "rhs": 0.0})

    return {
        "variables": variables,
        "objective": {"sense": "min", "coefficients": {y[l]: pr for l in L}, "constant": 0.0},
        "constraints": constraints,
    }
