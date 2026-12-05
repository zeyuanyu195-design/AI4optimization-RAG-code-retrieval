def build_model():
    src_rows = read_csv("data/sources.csv")
    fc_rows = read_csv("data/fixed_costs.csv")
    dem_rows = read_csv("data/demand_centers.csv")
    amm_rows = read_csv("data/ammonia_costs.csv")
    fer_rows = read_csv("data/fertilizer_costs.csv")

    I = [r["source"] for r in src_rows]
    ID = [r["source"] for r in src_rows if r["is_domestic"] == "1"]
    K = [r["demand_center"] for r in dem_rows]

    fc_a = {r["plant"]: float(r["ammonia_fixed_cost"]) for r in fc_rows}
    fc_f = {r["plant"]: float(r["fertilizer_fixed_cost"]) for r in fc_rows}
    dem = {r["demand_center"]: float(r["demand"]) for r in dem_rows}
    c = {(r["source"], r["plant"]): float(r["unit_cost"]) for r in amm_rows}
    d = {(r["source"], r["demand_center"]): float(r["unit_cost"]) for r in fer_rows}
    bigm = sum(dem[k] for k in K)

    x = {(i, jd): f"x[{i},{jd}]" for i in I for jd in ID}
    y = {(j, k): f"y[{j},{k}]" for j in I for k in K}
    w = {id_: f"w[{id_}]" for id_ in ID}
    z = {jd: f"z[{jd}]" for jd in ID}

    variables = []
    for i in I:
        for jd in ID:
            variables.append({"name": x[i, jd], "type": "continuous", "lb": 0, "ub": None})
    for j in I:
        for k in K:
            variables.append({"name": y[j, k], "type": "continuous", "lb": 0, "ub": None})
    for id_ in ID:
        variables.append({"name": w[id_], "type": "binary", "lb": 0, "ub": 1})
    for jd in ID:
        variables.append({"name": z[jd], "type": "binary", "lb": 0, "ub": 1})

    obj_coef = {}
    for id_ in ID:
        obj_coef[w[id_]] = fc_a[id_]
    for jd in ID:
        obj_coef[z[jd]] = fc_f[jd]
    for i in I:
        for jd in ID:
            obj_coef[x[i, jd]] = c[i, jd]
    for j in I:
        for k in K:
            obj_coef[y[j, k]] = d[j, k]

    constraints = []
    for jd in ID:
        coef = {x[i, jd]: 1 for i in I}
        for k in K:
            coef[y[jd, k]] = -1
        constraints.append({"name": f"ab[{jd}]", "coefficients": coef, "sense": ">=", "rhs": 0})

    for k in K:
        coef = {y[j, k]: 1 for j in I}
        constraints.append({"name": f"fd[{k}]", "coefficients": coef, "sense": ">=", "rhs": dem[k]})

    for id_ in ID:
        coef = {x[id_, jd]: -1 for jd in ID}
        coef[w[id_]] = bigm
        constraints.append({"name": f"ia[{id_}]", "coefficients": coef, "sense": ">=", "rhs": 0})

    for jd in ID:
        coef = {y[jd, k]: -1 for k in K}
        coef[z[jd]] = bigm
        constraints.append({"name": f"ifu[{jd}]", "coefficients": coef, "sense": ">=", "rhs": 0})

    return {
        "variables": variables,
        "objective": {"sense": "min", "coefficients": obj_coef, "constant": 0},
        "constraints": constraints,
    }
