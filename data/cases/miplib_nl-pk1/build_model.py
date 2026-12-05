def build_model():
    items = [int(r["item_id"]) for r in read_csv("data/items.csv")]
    dims = [(int(r["dimension_id"]), float(r["target_value"])) for r in read_csv("data/dimensions.csv")]

    by_dim = {k: [] for k, _ in dims}
    for r in read_csv("data/contributions.csv"):
        by_dim[int(r["dimension_id"])].append((int(r["item_id"]), float(r["contribution"])))

    d_var = "max_deviation"
    z = {i: f"select_item_{i}" for i in items}
    pos = {k: f"pos_dev_{k}" for k, _ in dims}
    neg = {k: f"neg_dev_{k}" for k, _ in dims}

    variables = [{"name": d_var, "type": "continuous", "lb": 0, "ub": None}]
    variables += [{"name": z[i], "type": "binary", "lb": 0, "ub": 1} for i in items]
    for k, _ in dims:
        variables.append({"name": pos[k], "type": "continuous", "lb": 0, "ub": None})
        variables.append({"name": neg[k], "type": "continuous", "lb": 0, "ub": None})

    objective = {"sense": "min", "coefficients": {d_var: 1.0}, "constant": 0}

    constraints = []
    for k, target in dims:
        bal = {}
        for i, val in by_dim[k]:
            bal[z[i]] = bal.get(z[i], 0.0) + val
        bal[pos[k]] = 1.0
        bal[neg[k]] = -1.0
        constraints.append({"name": f"balance_dim_{k}", "coefficients": bal, "sense": "=", "rhs": target})
        constraints.append({"name": f"max_dev_pos_{k}", "coefficients": {d_var: 1.0, pos[k]: -1.0}, "sense": ">=", "rhs": 0.0})
        constraints.append({"name": f"max_dev_neg_{k}", "coefficients": {d_var: 1.0, neg[k]: -1.0}, "sense": ">=", "rhs": 0.0})

    return {"variables": variables, "objective": objective, "constraints": constraints}
