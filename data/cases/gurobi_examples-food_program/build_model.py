def build_model():
    par = {r["parameter"]: float(r["value"]) for r in read_csv("data/parameters.csv")}
    max_proc = par["max_procurement"]
    mult = par["max_nutrient_multiplier"]

    ns_set, nts_set, nb_set, dem = {}, {}, {}, {}
    for r in read_csv("data/node_types.csv"):
        nm = r["Name"]
        if nm.endswith(" S"):
            ns_set[nm[:-2]] = 1
        if nm.endswith("TS"):
            nts_set[nm[:-3]] = 1
        if nm.endswith("D"):
            c = nm[:-2]
            nb_set[c] = 1
            dem[c] = float(r["Demand"])

    N_S = sorted(ns_set.keys())
    N_B = sorted(nb_set.keys())
    all_c = {}
    for c in list(ns_set.keys()) + list(nts_set.keys()) + list(nb_set.keys()):
        all_c[c] = 1
    N = sorted(all_c.keys())

    tcost = {}
    for r in read_csv("data/edge_costs.csv"):
        tcost[r["A"], r["B"]] = float(r["tCost"])
    edges = list(tcost.keys())

    nr_rows = read_csv_rows("data/nutrient_requirements.csv")
    U = [u for u in nr_rows[0] if u != "Type"]
    nr_dict = dict(zip(nr_rows[0], nr_rows[1]))
    m_req = {u: float(nr_dict[u]) for u in U}

    fn_rows = read_csv("data/food_nutrition.csv")
    F = sorted([r["Food"] for r in fn_rows])
    v_nut = {(r["Food"], u): float(r[u]) for r in fn_rows for u in U}

    p_cost = {(r["supplier"], r["food"]): float(r["Mean"]) for r in read_csv("data/food_costs.csv")}
    ip = {r["Food"]: float(r["InternationalPrice"]) for r in read_csv("data/food_internationalprice.csv")}
    for f in F:
        for i in N_S:
            if (i, f) not in p_cost:
                p_cost[i, f] = ip[f]

    dm = {i: [a for (a, b) in edges if b == i] for i in N}
    dp = {i: [b for (a, b) in edges if a == i] for i in N}

    rv = {(f, j): f"r[{f},{j}]" for f in F for j in N_B}
    sv = {(f, i): f"s[{f},{i}]" for f in F for i in N_S}
    xv = {(f, i, j): f"x[{f},{i},{j}]" for f in F for (i, j) in edges}

    variables = [{"name": rv[k], "type": "continuous", "lb": 0, "ub": None} for k in rv]
    variables += [{"name": sv[k], "type": "continuous", "lb": 0, "ub": max_proc} for k in sv]
    variables += [{"name": xv[k], "type": "continuous", "lb": 0, "ub": None} for k in xv]

    obj = {sv[f, i]: p_cost[i, f] for f in F for i in N_S}
    for f in F:
        for (i, j) in edges:
            obj[xv[f, i, j]] = tcost[i, j]

    cons = []
    for u in U:
        for j in N_B:
            coef = {rv[f, j]: v_nut[f, u] for f in F if v_nut[f, u] != 0.0}
            cons.append({"name": f"nut_lo[{u},{j}]", "coefficients": coef, "sense": ">=", "rhs": m_req[u]})
            cons.append({"name": f"nut_hi[{u},{j}]", "coefficients": coef.copy(), "sense": "<=", "rhs": mult * m_req[u]})

    for f in F:
        for i in N:
            coef = {}
            for j in dm[i]:
                coef[xv[f, j, i]] = coef.get(xv[f, j, i], 0.0) + 1.0
            for j in dp[i]:
                coef[xv[f, i, j]] = coef.get(xv[f, i, j], 0.0) - 1.0
            if i in nb_set:
                coef[rv[f, i]] = -dem[i]
            if i in ns_set:
                coef[sv[f, i]] = 1.0
            if i in nb_set or i in ns_set:
                cons.append({"name": f"flow[{f},{i}]", "coefficients": coef, "sense": "=", "rhs": 0.0})

    return {"variables": variables, "objective": {"sense": "min", "coefficients": obj, "constant": 0.0}, "constraints": cons}
