def build_model():
    v_rows = read_csv("data/variables.csv")
    c_rows = read_csv("data/constraints.csv")
    a_rows = read_csv("data/coefficients.csv")

    J = [r["variable"] for r in v_rows]
    lb = {r["variable"]: float(r["lower_bound"]) for r in v_rows}
    ub = {r["variable"]: float(r["upper_bound"]) for r in v_rows}
    obj_c = {r["variable"]: float(r["obj_coeff"]) for r in v_rows}

    co = {r["constraint"]: {} for r in c_rows}
    for r in a_rows:
        co[r["constraint"]][r["variable"]] = float(r["coefficient"])

    variables = [{"name": j, "type": "continuous", "lb": lb[j], "ub": ub[j]} for j in J]
    objective = {"sense": "min", "coefficients": obj_c, "constant": 0.0}
    constraints = [
        {"name": r["constraint"], "coefficients": co[r["constraint"]], "sense": r["sense"], "rhs": float(r["rhs"])}
        for r in c_rows
    ]
    return {"variables": variables, "objective": objective, "constraints": constraints}
