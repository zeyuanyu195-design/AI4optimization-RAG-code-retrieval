def build_model():
    mat_rows = read_csv("data/materials.csv")
    elem_rows = read_csv("data/elements.csv")
    comp_rows = read_csv("data/composition.csv")
    params = {r["parameter"]: float(r["value"]) for r in read_csv("data/parameters.csv")}

    S = [r["material"] for r in mat_rows]
    E = [r["element"] for r in elem_rows]
    min_use = {r["material"]: float(r["min_use"]) for r in mat_rows}
    inv = {r["material"]: (float(r["inventory"]) if r["inventory"].strip() != "" else None) for r in mat_rows}
    cost = {r["material"]: float(r["cost"]) for r in mat_rows}
    b_min = {r["element"]: float(r["min_spec"]) for r in elem_rows}
    b_max = {r["element"]: (float(r["max_spec"]) if r["max_spec"].strip() != "" else None) for r in elem_rows}
    prop = {(r["element"], r["material"]): float(r["proportion"]) for r in comp_rows}
    ingot_wt = params["ingot_weight"]

    x = {s: f"x[{s}]" for s in S}
    bc = {e: f"bc[{e}]" for e in E}

    variables = [{"name": x[s], "type": "continuous", "lb": min_use[s], "ub": inv[s]} for s in S]
    variables.extend([{"name": bc[e], "type": "continuous", "lb": b_min[e], "ub": b_max[e]} for e in E])

    objective = {"sense": "min", "coefficients": {x[s]: cost[s] for s in S}, "constant": 0.0}

    constraints = [{"name": "yield", "coefficients": {x[s]: 1.0 for s in S}, "sense": "=", "rhs": ingot_wt}]
    for e in E:
        coeffs = {bc[e]: 1.0}
        for s in S:
            if (e, s) in prop:
                coeffs[x[s]] = -prop[e, s]
        constraints.append({"name": f"ebal[{e}]", "coefficients": coeffs, "sense": "=", "rhs": 0.0})

    return {"variables": variables, "objective": objective, "constraints": constraints}
