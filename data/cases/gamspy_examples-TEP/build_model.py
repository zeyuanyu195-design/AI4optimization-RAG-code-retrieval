def build_model():
    par = {k: float(v) for k, v in read_csv_rows("data/parameters.csv")[1:]}
    sb = par["sbase_mva"]
    op_mult = par["planning_years"] * par["hours_per_year"]
    voll = par["voll_per_pu_h"]
    cscale = par["cost_scale_usd_per_musd"]
    ang_lim = par["angle_limit_rad"]
    m_span = par["big_m_angle_span"]

    bu = read_csv_rows("data/buses.csv")[1:]
    B = [b for b, _, _ in bu]
    pd_pu = {b: float(d) / sb for b, d, _ in bu}
    slack = {b for b, _, s in bu if int(s) == 1}

    ge = read_csv_rows("data/generators.csv")[1:]
    G = [g for g, _, _, _, _ in ge]
    gbus = {g: b for g, b, _, _, _ in ge}
    gcost = {g: float(c) for g, _, c, _, _ in ge}
    pmin = {g: float(lo) / sb for g, _, _, lo, _ in ge}
    pmax = {g: float(hi) / sb for g, _, _, _, hi in ge}

    K = [k for (k,) in read_csv_rows("data/circuits.csv")[1:]]
    k1 = K[0]

    E, bij, lim_pu, inv, stat = [], {}, {}, {}, {}
    for u, v, x_s, lim_s, c_s, st_s in read_csv_rows("data/branches.csv")[1:]:
        b_val = 1.0 / float(x_s)
        l_val = float(lim_s) / sb
        c_val = float(c_s)
        s_val = int(st_s)
        for i, j in ((u, v), (v, u)):
            E.append((i, j))
            bij[i, j] = b_val
            lim_pu[i, j] = l_val
            inv[i, j] = c_val
            stat[i, j] = s_val
    M = max(bij[e] * m_span for e in E)

    v_pg = {g: f"Pg[{g}]" for g in G}
    v_ls = {i: f"LS[{i}]" for i in B}
    v_dl = {i: f"delta[{i}]" for i in B}
    v_fl = {(i, j, k): f"Pij[{i},{j},{k}]" for i, j in E for k in K}
    v_al = {(i, j, k): f"alpha[{i},{j},{k}]" for i, j in E for k in K}

    variables = (
        [{"name": v_pg[g], "type": "continuous", "lb": pmin[g], "ub": pmax[g]} for g in G]
        + [{"name": v_ls[i], "type": "continuous", "lb": 0.0, "ub": pd_pu[i]} for i in B]
        + [{"name": v_dl[i], "type": "continuous", "lb": 0.0 if i in slack else -ang_lim, "ub": 0.0 if i in slack else ang_lim} for i in B]
        + [{"name": v_fl[i, j, k], "type": "continuous", "lb": -lim_pu[i, j], "ub": lim_pu[i, j]} for i, j in E for k in K]
        + [{"name": v_al[i, j, k], "type": "binary", "lb": 0, "ub": 1} for i, j in E for k in K]
    )

    obj = {v_pg[g]: op_mult * sb * gcost[g] for g in G}
    for i in B:
        obj[v_ls[i]] = op_mult * voll
    for i, j in E:
        for k in K:
            if k != k1 or stat[i, j] == 0:
                obj[v_al[i, j, k]] = cscale * 0.5 * inv[i, j]

    constraints = []
    for i, j in E:
        b_ij, l_ij = bij[i, j], lim_pu[i, j]
        if stat[i, j] == 1:
            constraints.append({"name": f"fix[{i},{j},{k1}]", "coefficients": {v_al[i, j, k1]: 1.0}, "sense": "=", "rhs": 1.0})
        for k in K:
            constraints.append({"name": f"c1a[{i},{j},{k}]", "coefficients": {v_fl[i, j, k]: 1.0, v_dl[i]: -b_ij, v_dl[j]: b_ij, v_al[i, j, k]: M}, "sense": "<=", "rhs": M})
            constraints.append({"name": f"c1b[{i},{j},{k}]", "coefficients": {v_fl[i, j, k]: 1.0, v_dl[i]: -b_ij, v_dl[j]: b_ij, v_al[i, j, k]: -M}, "sense": ">=", "rhs": -M})
            constraints.append({"name": f"c1c[{i},{j},{k}]", "coefficients": {v_fl[i, j, k]: 1.0, v_al[i, j, k]: -l_ij}, "sense": "<=", "rhs": 0.0})
            constraints.append({"name": f"c1d[{i},{j},{k}]", "coefficients": {v_fl[i, j, k]: 1.0, v_al[i, j, k]: l_ij}, "sense": ">=", "rhs": 0.0})
            constraints.append({"name": f"c1e[{i},{j},{k}]", "coefficients": {v_al[i, j, k]: 1.0, v_al[j, i, k]: -1.0}, "sense": "=", "rhs": 0.0})

    for i in B:
        co = {v_ls[i]: 1.0}
        for g in G:
            if gbus[g] == i:
                co[v_pg[g]] = 1.0
        for u, v in E:
            if u == i:
                for k in K:
                    co[v_fl[u, v, k]] = -1.0
        constraints.append({"name": f"bal[{i}]", "coefficients": co, "sense": "=", "rhs": pd_pu[i]})

    return {
        "variables": variables,
        "objective": {"sense": "min", "coefficients": obj, "constant": 0},
        "constraints": constraints,
    }
