def build_model():
    city_rows = read_csv("data/cities.csv")
    dist_rows = read_csv("data/distances.csv")

    V = [int(r["city"]) for r in city_rows]
    n = len(V)
    r0 = V[0]
    Vp = V[1:]
    c = {(int(r["city_i"]), int(r["city_j"])): float(r["distance"]) for r in dist_rows}

    A = [(i, j) for i in V for j in V if i != j]
    Af = [(i, j) for i in V for j in Vp if i != j]

    x = {(i, j): f"x[{i},{j}]" for i, j in A}
    f = {(i, j): f"f[{i},{j}]" for i, j in Af}

    variables = [{"name": x[i, j], "type": "binary", "lb": 0, "ub": 1} for i, j in A]
    variables += [{"name": f[i, j], "type": "continuous", "lb": 0, "ub": None} for i, j in Af]
    obj = {x[i, j]: c[i, j] for i, j in A}

    rows = []
    for i in V:
        rows.append(({x[i, j]: 1.0 for j in V if j != i}, "=", 1.0))
        rows.append(({x[j, i]: 1.0 for j in V if j != i}, "=", 1.0))

    rows.append(({f[r0, j]: 1.0 for j in Vp}, "=", float(n - 1)))

    for i in Vp:
        co = {f[j, i]: 1.0 for j in V if j != i}
        for j in Vp:
            if j != i:
                co[f[i, j]] = -1.0
        rows.append((co, "=", 1.0))

    for i, j in Af:
        cap = float(n - 1 if i == r0 else n - 2)
        rows.append(({f[i, j]: 1.0, x[i, j]: -cap}, "<=", 0.0))

    constraints = [{"name": f"c{idx}", "coefficients": co, "sense": sn, "rhs": rh} for idx, (co, sn, rh) in enumerate(rows)]
    return {
        "variables": variables,
        "objective": {"sense": "min", "coefficients": obj, "constant": 0.0},
        "constraints": constraints,
    }
