def build_model():
    plants = read_csv("data/plants.csv")
    modes = read_csv("data/modes.csv")
    scenarios = read_csv("data/scenarios.csv")
    op_rows = read_csv("data/operating_costs.csv")
    params = {r["parameter"]: float(r["value"]) for r in read_csv("data/parameters.csv")}

    I = [r["plant"] for r in plants]
    c_inv = {r["plant"]: float(r["investment_cost"]) for r in plants}

    J = [r["mode"] for r in modes]
    is_unc = {r["mode"]: int(r["is_uncertain"]) for r in modes}
    base_dem = {r["mode"]: float(r["base_demand"]) for r in modes}

    S = [r["scenario"] for r in scenarios]
    prob = {r["scenario"]: float(r["probability"]) for r in scenarios}
    unc_dem = {r["scenario"]: float(r["uncertain_demand"]) for r in scenarios}

    f_op = {(r["plant"], r["mode"]): float(r["operating_cost"]) for r in op_rows}
    ds = {(j, s): (unc_dem[s] if is_unc[j] == 1 else base_dem[j]) for j in J for s in S}

    min_cap = params["min_installed_capacity"]
    budget = params["budget_limit"]

    x = {i: f"x[{i}]" for i in I}
    ys = {(i, j, s): f"ys[{i},{j},{s}]" for i in I for j in J for s in S}

    variables = [{"name": x[i], "type": "continuous", "lb": 0, "ub": None} for i in I]
    for i in I:
        for j in J:
            for s in S:
                variables.append({"name": ys[i, j, s], "type": "continuous", "lb": 0, "ub": None})

    obj_coeff = {x[i]: c_inv[i] for i in I}
    for i in I:
        for j in J:
            for s in S:
                obj_coeff[ys[i, j, s]] = prob[s] * f_op[i, j]

    constraints = [
        {"name": "mincap", "coefficients": {x[i]: 1.0 for i in I}, "sense": ">=", "rhs": min_cap},
        {"name": "bbal", "coefficients": {x[i]: c_inv[i] for i in I}, "sense": "<=", "rhs": budget},
    ]
    for i in I:
        for s in S:
            coeffs = {ys[i, j, s]: 1.0 for j in J}
            coeffs[x[i]] = -1.0
            constraints.append({"name": f"powbals[{i},{s}]", "coefficients": coeffs, "sense": "<=", "rhs": 0.0})
    for j in J:
        for s in S:
            coeffs = {ys[i, j, s]: 1.0 for i in I}
            constraints.append({"name": f"dembals[{j},{s}]", "coefficients": coeffs, "sense": ">=", "rhs": ds[j, s]})

    return {
        "variables": variables,
        "objective": {"sense": "min", "coefficients": obj_coeff, "constant": 0.0},
        "constraints": constraints,
    }
