def build_model():
    par = {r["parameter"]: int(float(r["value"])) for r in read_csv("data/parameters.csv")}
    n = par["n"]
    rules = read_csv("data/network_rules.csv")

    x = {i: f"x[{i}]" for i in range(n + 1)}
    z = {(i, m): f"z[{i},{m}]" for i in range(1, n + 1) for m in range(8)}

    variables = (
        [{"name": x[i], "type": "binary", "lb": 0, "ub": 1} for i in range(n + 1)]
        + [{"name": z[i, m], "type": "binary", "lb": 0, "ub": 1} for i in range(1, n + 1) for m in range(8)]
    )

    constraints = [{"name": "fix_x0", "coefficients": {x[0]: 1.0}, "sense": "=", "rhs": 0.0}]
    for r in rules:
        i, j, k, l = int(r["i"]), int(r["j"]), int(r["k"]), int(r["l"])
        b = [int(r[f"b{m}"]) for m in range(8)]
        constraints.append({"name": f"unique_config_{i}", "coefficients": {z[i, m]: 1.0 for m in range(8)}, "sense": "=", "rhs": 1.0})
        constraints.append({"name": f"input_j_{i}", "coefficients": {x[j]: 1.0, **{z[i, m]: -1.0 for m in (4, 5, 6, 7)}}, "sense": "=", "rhs": 0.0})
        constraints.append({"name": f"input_k_{i}", "coefficients": {x[k]: 1.0, **{z[i, m]: -1.0 for m in (2, 3, 6, 7)}}, "sense": "=", "rhs": 0.0})
        constraints.append({"name": f"input_l_{i}", "coefficients": {x[l]: 1.0, **{z[i, m]: -1.0 for m in (1, 3, 5, 7)}}, "sense": "=", "rhs": 0.0})
        constraints.append({"name": f"fixed_point_{i}", "coefficients": {x[i]: 1.0, **{z[i, m]: -float(b[m]) for m in range(8) if b[m]}}, "sense": "=", "rhs": 0.0})

    return {"variables": variables, "objective": {"sense": "min", "coefficients": {x[1]: 1.0}, "constant": 0.0}, "constraints": constraints}
