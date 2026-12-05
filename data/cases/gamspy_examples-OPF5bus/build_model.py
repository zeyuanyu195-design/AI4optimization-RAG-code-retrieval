def build_model():
    buses = read_csv_rows("data/buses.csv")[1:]
    gens = read_csv_rows("data/generators.csv")[1:]
    brs = read_csv_rows("data/branches.csv")[1:]
    par = {k: float(v) for k, v in read_csv_rows("data/parameters.csv")[1:]}
    sb, amax = par["sbase_mva"], par["max_angle_rad"]

    B = [b for b, _, _ in buses]
    slack = {b: s == "1" for b, s, _ in buses}
    load = {b: float(ld) / sb for b, _, ld in buses}

    G = [g for g, _, _, _, _ in gens]
    gbus = {g: b for g, b, _, _, _ in gens}
    gcost = {g: float(c) * sb for g, _, c, _, _ in gens}
    pmin = {g: float(lo) / sb for g, _, _, lo, _ in gens}
    pmax = {g: float(hi) / sb for g, _, _, _, hi in gens}

    E, bij, flim = [], {}, {}
    for u, v, x, lim in brs:
        su, fm = 1.0 / float(x), float(lim) / sb
        for i, j in ((u, v), (v, u)):
            E.append((i, j))
            bij[i, j] = su
            flim[i, j] = fm

    pg = {g: f"Pg[{g}]" for g in G}
    dl = {b: f"delta[{b}]" for b in B}
    pf = {(i, j): f"Pij[{i},{j}]" for i, j in E}

    variables = [{"name": pg[g], "type": "continuous", "lb": pmin[g], "ub": pmax[g]} for g in G]
    variables += [{"name": dl[b], "type": "continuous", "lb": 0.0 if slack[b] else -amax, "ub": 0.0 if slack[b] else amax} for b in B]
    variables += [{"name": pf[i, j], "type": "continuous", "lb": -flim[i, j], "ub": flim[i, j]} for i, j in E]

    constraints = []
    for i, j in E:
        constraints.append({
            "name": f"flow[{i},{j}]",
            "coefficients": {pf[i, j]: 1.0, dl[i]: -bij[i, j], dl[j]: bij[i, j]},
            "sense": "=",
            "rhs": 0.0,
        })
    for b in B:
        co = {pg[g]: 1.0 for g in G if gbus[g] == b}
        for i, j in E:
            if i == b:
                co[pf[i, j]] = -1.0
        constraints.append({"name": f"balance[{b}]", "coefficients": co, "sense": "=", "rhs": load[b]})

    return {
        "variables": variables,
        "objective": {"sense": "min", "coefficients": {pg[g]: gcost[g] for g in G}, "constant": 0.0},
        "constraints": constraints,
    }
