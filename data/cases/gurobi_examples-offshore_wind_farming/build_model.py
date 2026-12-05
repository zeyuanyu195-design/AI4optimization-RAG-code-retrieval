def build_model():
    locs = read_csv("data/locations.csv")
    cables = read_csv("data/cables.csv")
    V = [r["location"] for r in locs]
    supply = {r["location"]: float(r["supply_mw"]) for r in locs}
    E = [(r["from_location"], r["to_location"]) for r in cables]
    cap = {(r["from_location"], r["to_location"]): float(r["capacity_mw"]) for r in cables}
    fcost = {(r["from_location"], r["to_location"]): float(r["flow_cost_per_mw"]) for r in cables}
    icost = {(r["from_location"], r["to_location"]): float(r["fixed_install_cost"]) for r in cables}
    x = {e: f"flow[{e[0]},{e[1]}]" for e in E}
    y = {e: f"install[{e[0]},{e[1]}]" for e in E}

    variables = [{"name": y[e], "type": "binary", "lb": 0, "ub": 1} for e in E]
    variables += [{"name": x[e], "type": "continuous", "lb": 0, "ub": None} for e in E]
    obj = {x[e]: fcost[e] for e in E}
    for e in E:
        obj[y[e]] = icost[e]
    constraints = []
    for v in V:
        coef = {}
        for e in E:
            if e[0] == v:
                coef[x[e]] = coef.get(x[e], 0) + 1
            if e[1] == v:
                coef[x[e]] = coef.get(x[e], 0) - 1
        constraints.append({"name": f"flow_conservation[{v}]", "coefficients": coef, "sense": "=", "rhs": supply[v]})
    for e in E:
        constraints.append({"name": f"install2flow[{e[0]},{e[1]}]", "coefficients": {x[e]: 1, y[e]: -cap[e]}, "sense": "<=", "rhs": 0})
    return {"variables": variables, "objective": {"sense": "min", "coefficients": obj, "constant": 0}, "constraints": constraints}
