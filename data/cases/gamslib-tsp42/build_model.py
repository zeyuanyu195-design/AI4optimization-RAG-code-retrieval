def build_model():
    cities = read_csv("data/cities.csv")
    dist_rows = read_csv("data/distances.csv")
    I = [r["city"] for r in cities]
    n = len(I)
    r0 = I[0]
    V_nonroot = I[1:]
    LT = [(r["city_i"], r["city_j"]) for r in dist_rows]
    d = {(r["city_i"], r["city_j"]): float(r["distance"]) for r in dist_rows}
    A = [(u, v) for u in I for v in V_nonroot if u != v]

    x = {(i, j): f"x[{i},{j}]" for i, j in LT}
    f = {(u, v): f"f[{u},{v}]" for u, v in A}

    variables = [{"name": x[i, j], "type": "binary", "lb": 0, "ub": 1} for i, j in LT]
    variables.extend([{"name": f[u, v], "type": "continuous", "lb": 0, "ub": None} for u, v in A])

    objective = {"sense": "min", "coefficients": {x[i, j]: d[i, j] for i, j in LT}, "constant": 0}

    constraints = []
    lt_set = set(LT)
    for k in I:
        coeffs = {}
        for m in I:
            if (m, k) in lt_set:
                coeffs[x[m, k]] = 1
            elif (k, m) in lt_set:
                coeffs[x[k, m]] = 1
        constraints.append({"name": f"twomatch[{k}]", "coefficients": coeffs, "sense": "=", "rhs": 2})

    constraints.append({
        "name": "origin_dispatch",
        "coefficients": {f[r0, v]: 1 for v in V_nonroot},
        "sense": "=",
        "rhs": n - 1,
    })

    for k in V_nonroot:
        coeffs = {f[u, k]: 1 for u in I if u != k}
        for v in V_nonroot:
            if v != k:
                coeffs[f[k, v]] = -1
        constraints.append({"name": f"flow_bal[{k}]", "coefficients": coeffs, "sense": "=", "rhs": 1})

    for i, j in LT:
        if j == r0:
            constraints.append({
                "name": f"cap[{i},{j}]",
                "coefficients": {f[r0, i]: 1, x[i, j]: -(n - 1)},
                "sense": "<=",
                "rhs": 0,
            })
        else:
            constraints.append({
                "name": f"cap[{i},{j}]",
                "coefficients": {f[i, j]: 1, f[j, i]: 1, x[i, j]: -(n - 2)},
                "sense": "<=",
                "rhs": 0,
            })

    return {"variables": variables, "objective": objective, "constraints": constraints}
