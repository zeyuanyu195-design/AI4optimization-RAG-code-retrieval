def build_model():
    p_rows = read_csv("data/plants.csv")
    c_rows = read_csv("data/clients.csv")
    r_rows = read_csv("data/regions.csv")
    bp_rows = read_csv("data/pwl_breakpoints.csv")

    F = [int(r["plant"]) for r in p_rows]
    C = [int(r["client"]) for r in c_rows]
    R = [int(r["region"]) for r in r_rows]
    K = sorted({int(r["point"]) for r in bp_rows})
    D = len(K)
    S = list(range(D - 1))

    xf = {int(r["plant"]): float(r["x_coord"]) for r in p_rows}
    yf = {int(r["plant"]): float(r["y_coord"]) for r in p_rows}
    cap = {int(r["plant"]): float(r["max_capacity"]) for r in p_rows}
    xc = {int(r["client"]): float(r["x_coord"]) for r in c_rows}
    yc = {int(r["client"]): float(r["y_coord"]) for r in c_rows}
    dem = {int(r["client"]): float(r["demand"]) for r in c_rows}
    xmin = {int(r["region"]): float(r["x_min"]) for r in r_rows}
    xmax = {int(r["region"]): float(r["x_max"]) for r in r_rows}

    vp = {(int(r["plant"]), int(r["point"])): float(r["capacity_point"]) for r in bp_rows}
    vn = {(int(r["plant"]), int(r["point"])): float(r["installation_cost"]) for r in bp_rows}

    dist = {(f, j): round(((xf[f] - xc[j]) ** 2 + (yf[f] - yc[j]) ** 2) ** 0.5, 1) for f in F for j in C}

    z = {f: f"z[{f}]" for f in F}
    u = {f: f"u[{f}]" for f in F}
    x = {(f, j): f"x[{f},{j}]" for f in F for j in C}
    y = {f: f"y[{f}]" for f in F}
    w = {(f, k): f"w[{f},{k}]" for f in F for k in K}
    b = {(f, s): f"b[{f},{s}]" for f in F for s in S}

    variables = [{"name": z[f], "type": "continuous", "lb": 0, "ub": cap[f]} for f in F]
    variables += [{"name": u[f], "type": "binary", "lb": 0, "ub": 1} for f in F]
    variables += [{"name": x[f, j], "type": "continuous", "lb": 0, "ub": None} for f in F for j in C]
    variables += [{"name": y[f], "type": "continuous", "lb": 0, "ub": None} for f in F]
    variables += [{"name": w[f, k], "type": "continuous", "lb": 0, "ub": None} for f in F for k in K]
    variables += [{"name": b[f, s], "type": "binary", "lb": 0, "ub": 1} for f in F for s in S]

    obj = {**{x[f, j]: dist[f, j] for f in F for j in C}, **{y[f]: 1.0 for f in F}}

    rows = []
    for f in F:
        rows.append(({z[f]: 1.0, u[f]: -cap[f]}, "<=", 0.0))
    for r in R:
        fr = [f for f in F if xmin[r] <= xf[f] <= xmax[r]]
        rows.append(({u[f]: 1.0 for f in fr}, "<=", 1.0))
    for j in C:
        rows.append(({x[f, j]: 1.0 for f in F}, "=", dem[j]))
    for f in F:
        rows.append(({**{x[f, j]: 1.0 for j in C}, z[f]: -1.0}, "<=", 0.0))
        rows.append(({w[f, k]: 1.0 for k in K}, "=", 1.0))
        rows.append(({**{w[f, k]: -vp[f, k] for k in K if vp[f, k] != 0.0}, z[f]: 1.0}, "=", 0.0))
        rows.append(({**{w[f, k]: -vn[f, k] for k in K if vn[f, k] != 0.0}, y[f]: 1.0}, "=", 0.0))
        rows.append(({b[f, s]: 1.0 for s in S}, "=", 1.0))
        rows.append(({w[f, 0]: 1.0, b[f, 0]: -1.0}, "<=", 0.0))
        for k in K[1:-1]:
            rows.append(({w[f, k]: 1.0, b[f, k - 1]: -1.0, b[f, k]: -1.0}, "<=", 0.0))
        rows.append(({w[f, D - 1]: 1.0, b[f, D - 2]: -1.0}, "<=", 0.0))

    constraints = [{"name": f"c{idx}", "coefficients": co, "sense": sn, "rhs": rh} for idx, (co, sn, rh) in enumerate(rows)]
    return {
        "variables": variables,
        "objective": {"sense": "min", "coefficients": obj, "constant": 0.0},
        "constraints": constraints,
    }
