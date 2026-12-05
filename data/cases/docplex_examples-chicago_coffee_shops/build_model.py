def build_model():
    libs = read_csv("data/libraries.csv")
    dist_rows = read_csv("data/distances.csv")
    par = {r["parameter"]: float(r["value"]) for r in read_csv("data/parameters.csv")}

    L = [r["library_id"] for r in libs]
    K = int(par["nb_shops"])
    big = par["max_valid_distance_miles"]

    dist = {(c, c): 0.0 for c in L}
    for r in dist_rows:
        u, v, d = r["library_i"], r["library_j"], float(r["distance_miles"])
        dist[u, v] = d
        dist[v, u] = d

    y = {c: f"y[{c}]" for c in L}
    x = {(c, b): f"x[{c},{b}]" for c in L for b in L}

    variables = [{"name": y[c], "type": "binary", "lb": 0, "ub": 1} for c in L]
    variables += [{"name": x[c, b], "type": "binary", "lb": 0, "ub": 1} for c in L for b in L]

    obj = {x[c, b]: dist[c, b] for c in L for b in L if dist[c, b] != 0.0}

    rows = []
    for c in L:
        for b in L:
            if dist[c, b] >= big:
                rows.append(({x[c, b]: 1}, "=", 0))
    for b in L:
        for c in L:
            rows.append(({x[c, b]: 1, y[c]: -1}, "<=", 0))
    for b in L:
        rows.append(({x[c, b]: 1 for c in L}, "=", 1))
    rows.append(({y[c]: 1 for c in L}, "=", K))

    constraints = [{"name": f"c{k}", "coefficients": co, "sense": s, "rhs": rh} for k, (co, s, rh) in enumerate(rows)]
    return {"variables": variables, "objective": {"sense": "min", "coefficients": obj, "constant": 0}, "constraints": constraints}
