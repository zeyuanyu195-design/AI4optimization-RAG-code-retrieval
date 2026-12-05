def build_model():
    raw_rows = read_csv("data/raw_materials.csv")
    prod_rows = read_csv("data/products.csv")
    per_rows = read_csv("data/periods.csv")
    yield_rows = read_csv("data/yields.csv")
    out_rows = read_csv("data/outsourcing_costs.csv")
    node_rows = read_csv("data/nodes.csv")
    tree_rows = read_csv("data/scenario_tree.csv")
    dem_rows = read_csv("data/demands.csv")
    params = {r["parameter"]: float(r["value"]) for r in read_csv("data/parameters.csv")}

    I = [r["raw_material"] for r in raw_rows]
    J = [r["product"] for r in prod_rows]
    T = [r["period"] for r in per_rows]
    c = {r["raw_material"]: float(r["purchase_cost"]) for r in raw_rows}
    a = {(r["product"], r["raw_material"]): float(r["yield_rate"]) for r in yield_rows}
    f = {(r["product"], r["period"]): float(r["outsourcing_cost"]) for r in out_rows}
    b = params["inventory_capacity"]

    TN = [(r["period"], r["node"]) for r in node_rows]
    q = {r["node"]: float(r["conditional_prob"]) for r in node_rows}
    edges = [(r["parent_node"], r["child_node"]) for r in tree_rows]
    dem = {(r["node"], r["product"]): float(r["demand"]) for r in dem_rows}

    prob = {}
    for t, n in TN:
        if t == T[0]:
            prob[n] = q[n]
        else:
            prob[n] = sum(q[nn] * q[n] for nn, child in edges if child == n)

    x = {(i, t): f"x[{i},{t}]" for i in I for t in T}
    y = {(j, t, n): f"y[{j},{t},{n}]" for j in J for t, n in TN}

    variables = [{"name": x[i, t], "type": "continuous", "lb": 0, "ub": None} for i in I for t in T]
    variables.extend([{"name": y[j, t, n], "type": "continuous", "lb": 0, "ub": None} for j in J for t, n in TN])

    obj_coeffs = {x[i, t]: c[i] for i in I for t in T}
    obj_coeffs.update({y[j, t, n]: prob[n] * f[j, t] for j in J for t, n in TN})
    objective = {"sense": "min", "coefficients": obj_coeffs, "constant": 0}

    constraints = [
        {
            "name": "bal",
            "coefficients": {x[i, t]: 1.0 for i in I for t in T},
            "sense": "<=",
            "rhs": b,
        }
    ]
    for j in J:
        for t, n in TN:
            coeffs = {x[i, t]: a[j, i] for i in I}
            coeffs[y[j, t, n]] = 1.0
            constraints.append({
                "name": f"dembal[{j},{t},{n}]",
                "coefficients": coeffs,
                "sense": ">=",
                "rhs": dem[n, j],
            })

    return {"variables": variables, "objective": objective, "constraints": constraints}
