def build_model():
    assets = [r["asset"] for r in read_csv("data/assets.csv")]
    scen_rows = read_csv("data/scenarios.csv")
    scenarios = [r["scenario"] for r in scen_rows]
    target = {r["scenario"]: float(r["target_index"]) for r in scen_rows}
    ret = {(r["asset"], r["scenario"]): float(r["asset_return"]) for r in read_csv("data/asset_returns.csv")}
    par = {r["parameter"]: float(r["value"]) for r in read_csv("data/parameters.csv")}

    budget = par["budget"]
    n_steps = par["num_frontier_steps"]
    k_step = par["frontier_step"]
    pr = 1.0 / len(scenarios)

    P = {(i, l): 1.0 + ret[i, l] for i in assets for l in scenarios}
    EP = {i: sum(pr * P[i, l] for l in scenarios) for i in assets}
    min_mu = min(EP[i] for i in assets)
    max_mu = max(EP[i] for i in assets)
    mu_target = min_mu + k_step * ((max_mu - min_mu) / n_steps)

    x = {i: f"x[{i}]" for i in assets}
    reg = {l: f"Regrets[{l}]" for l in scenarios}

    variables = [{"name": x[i], "type": "continuous", "lb": 0.0, "ub": None} for i in assets]
    variables.extend([{"name": reg[l], "type": "continuous", "lb": 0.0, "ub": None} for l in scenarios])

    obj = {reg[l]: pr for l in scenarios}
    constraints = [
        {"name": "BudgetCon", "coefficients": {x[i]: 1.0 for i in assets}, "sense": "=", "rhs": budget},
        {"name": "ReturnCon", "coefficients": {x[i]: EP[i] for i in assets}, "sense": ">=", "rhs": mu_target * budget},
    ]
    for l in scenarios:
        co = {x[i]: P[i, l] for i in assets}
        co[reg[l]] = 1.0
        constraints.append({"name": f"RegretCon[{l}]", "coefficients": co, "sense": ">=", "rhs": target[l] * budget})

    return {
        "variables": variables,
        "objective": {"sense": "min", "coefficients": obj, "constant": 0.0},
        "constraints": constraints,
    }
