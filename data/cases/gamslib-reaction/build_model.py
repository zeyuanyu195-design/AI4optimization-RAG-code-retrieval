def build_model():
    chem_rows = read_csv("data/chemicals.csv")
    rule_rows = read_csv("data/reaction_rules.csv")

    V = [r["chemical"] for r in chem_rows]
    avail = [r["chemical"] for r in chem_rows if int(r["is_available"]) == 1]
    unavail = [r["chemical"] for r in chem_rows if int(r["is_unavailable"]) == 1]
    targets = [r["chemical"] for r in chem_rows if int(r["is_target"]) == 1]

    rxv_list = []
    reactants = {}
    for r in rule_rows:
        key = (r["reaction"], r["product"])
        if key not in reactants:
            rxv_list.append(key)
            reactants[key] = []
        reactants[key].append(r["reactant"])

    y = {v: f"y[{v}]" for v in V}
    variables = [{"name": y[v], "type": "binary", "lb": 0, "ub": 1} for v in V]
    obj_coeff = {y[v]: 1.0 for v in targets}

    constraints = []
    for rx, v in rxv_list:
        ants = reactants[rx, v]
        coeffs = {y[v]: 1.0}
        for vv in ants:
            coeffs[y[vv]] = coeffs.get(y[vv], 0.0) - 1.0
        constraints.append({
            "name": f"leq[{rx},{v}]",
            "coefficients": coeffs,
            "sense": ">=",
            "rhs": float(1 - len(ants)),
        })

    for v in avail:
        constraints.append({"name": f"avail[{v}]", "coefficients": {y[v]: 1.0}, "sense": "=", "rhs": 1.0})
    for v in unavail:
        constraints.append({"name": f"unavail[{v}]", "coefficients": {y[v]: 1.0}, "sense": "=", "rhs": 0.0})

    return {
        "variables": variables,
        "objective": {"sense": "min", "coefficients": obj_coeff, "constant": 0.0},
        "constraints": constraints,
    }
