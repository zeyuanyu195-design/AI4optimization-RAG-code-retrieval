def build_model():
    alloys = read_csv("data/alloys.csv")
    elements = read_csv("data/elements.csv")
    comp_rows = read_csv("data/composition.csv")
    params = {r["parameter"]: float(r["value"]) for r in read_csv("data/parameters.csv")}

    A = [r["alloy"] for r in alloys]
    E = [r["element"] for r in elements]
    price = {r["alloy"]: float(r["price"]) for r in alloys}
    rb = {r["element"]: float(r["required_pct"]) for r in elements}
    comp = {(r["element"], r["alloy"]): float(r["pct"]) for r in comp_rows}
    total_w = params["total_blend_pounds"]

    v = {a: f"v[{a}]" for a in A}
    variables = [{"name": v[a], "type": "continuous", "lb": 0, "ub": None} for a in A]
    objective = {"sense": "min", "coefficients": {v[a]: price[a] for a in A}, "constant": 0}

    constraints = []
    for e in E:
        constraints.append({
            "name": f"pc[{e}]",
            "coefficients": {v[a]: comp[e, a] for a in A},
            "sense": "=",
            "rhs": rb[e],
        })
    constraints.append({
        "name": "mb",
        "coefficients": {v[a]: 1.0 for a in A},
        "sense": "=",
        "rhs": total_w,
    })

    return {"variables": variables, "objective": objective, "constraints": constraints}
