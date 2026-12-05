def build_model():
    C = [r["circle"] for r in read_csv("data/circles.csv")]
    edge_rows = read_csv("data/edges.csv")
    params = {r["parameter"]: float(r["value"]) for r in read_csv("data/parameters.csv")}

    n = len(C)
    d_min = int(params["min_neighbor_diff"])
    big_m = n - 1 + d_min
    ord_val = {c: idx + 1 for idx, c in enumerate(C)}

    raw_pairs = {(r["circle1"], r["circle2"]) for r in edge_rows}
    NET = [(u, v) for u in C for v in C if (u, v) in raw_pairs or (v, u) in raw_pairs]

    x = {c: f"x[{c}]" for c in C}
    ll = {(u, v): f"ll[{u},{v}]" for u, v in NET}
    y = {(c, k): f"y[{c},{k}]" for c in C for k in C}

    variables = [{"name": x[c], "type": "integer", "lb": 1, "ub": n} for c in C]
    variables.extend([{"name": ll[u, v], "type": "binary", "lb": 0, "ub": 1} for u, v in NET])
    variables.extend([{"name": y[c, k], "type": "binary", "lb": 0, "ub": 1} for c in C for k in C])

    objective = {"sense": "min", "coefficients": {x[c]: 1.0 for c in C}, "constant": 0.0}

    constraints = []
    for u, v in NET:
        constraints.append({"name": f"less[{u},{v}]", "coefficients": {x[v]: 1.0, x[u]: -1.0, ll[u, v]: -big_m}, "sense": "<=", "rhs": -d_min})
        constraints.append({"name": f"more[{u},{v}]", "coefficients": {x[v]: 1.0, x[u]: -1.0, ll[v, u]: big_m}, "sense": ">=", "rhs": d_min})
        constraints.append({"name": f"cross[{u},{v}]", "coefficients": {ll[u, v]: 1.0, ll[v, u]: 1.0}, "sense": "=", "rhs": 1.0})

    for c in C:
        d_coef = {y[c, k]: -ord_val[k] for k in C}
        d_coef[x[c]] = 1.0
        constraints.append({"name": f"digit[{c}]", "coefficients": d_coef, "sense": "=", "rhs": 0.0})
        constraints.append({"name": f"rowsum[{c}]", "coefficients": {y[c, k]: 1.0 for k in C}, "sense": "=", "rhs": 1.0})

    for k in C:
        constraints.append({"name": f"colsum[{k}]", "coefficients": {y[c, k]: 1.0 for c in C}, "sense": "=", "rhs": 1.0})

    return {"variables": variables, "objective": objective, "constraints": constraints}
