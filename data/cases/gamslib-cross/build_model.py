def build_model():
    I = [r["item"] for r in read_csv("data/items.csv")]
    T = [r["period"] for r in read_csv("data/periods.csv")]
    P = [(r["item1"], r["item2"]) for r in read_csv("data/incompatible_pairs.csv")]
    params = {r["parameter"]: float(r["value"]) for r in read_csv("data/parameters.csv")}

    cap = params["boat_item_capacity"]
    TP = T[:-1]
    dr = {t: 1.0 if k % 2 == 0 else -1.0 for k, t in enumerate(T)}

    y = {(i, t): f"y[{i},{t}]" for i in I for t in T}
    cr = {(i, t): f"cross[{i},{t}]" for i in I for t in TP}
    dn = {t: f"done[{t}]" for t in T}

    variables = [{"name": y[i, t], "type": "binary", "lb": 0, "ub": 1} for i in I for t in T]
    variables += [{"name": cr[i, t], "type": "continuous", "lb": 0, "ub": None} for i in I for t in TP]
    variables += [{"name": dn[t], "type": "continuous", "lb": 0, "ub": None} for t in T]

    objective = {"sense": "max", "coefficients": {dn[t]: 1.0 for t in T}, "constant": 0}
    constraints = []

    for i in I:
        constraints.append({"name": f"init[{i}]", "coefficients": {y[i, T[0]]: 1.0}, "sense": "=", "rhs": 0.0})
        for t in T:
            constraints.append({"name": f"done_ub[{i},{t}]", "coefficients": {dn[t]: 1.0, y[i, t]: -1.0}, "sense": "<=", "rhs": 0.0})

    for k, t in enumerate(TP):
        tn = T[k + 1]
        for i in I:
            constraints.append({
                "name": f"def_cross[{i},{tn}]",
                "coefficients": {y[i, tn]: 1.0, y[i, t]: -1.0, cr[i, t]: -dr[t]},
                "sense": "=",
                "rhs": 0.0,
            })
        constraints.append({
            "name": f"lim_cross[{tn}]",
            "coefficients": {cr[i, t]: 1.0 for i in I},
            "sense": "<=",
            "rhs": cap,
        })

    for idx, (u, v) in enumerate(P):
        for t in T:
            d = dr[t]
            constraints.append({
                "name": f"safe[{idx},{t}]",
                "coefficients": {y[u, t]: d, y[v, t]: d, dn[t]: -1.0},
                "sense": "<=",
                "rhs": d,
            })

    return {"variables": variables, "objective": objective, "constraints": constraints}
