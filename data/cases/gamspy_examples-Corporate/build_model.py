def build_model():
    bc, as_, sc, ar, pa = [read_csv_rows(f"data/{f}.csv")[1:] for f in ("broad_classes", "assets", "scenarios", "asset_returns", "parameters")]
    par = {k: float(v) for k, v in pa}
    J = [j for (j,) in bc]
    L = [l for (l,) in sc]
    I, cl, rw = [], {}, {}
    for a, c, u in as_:
        I.append(a)
        cl[a], rw[a] = c, float(u)
    ws = sum(rw.values())
    aw = {a: rw[a] / ws for a in I}
    bw = {j: sum(aw[a] for a in I if cl[a] == j) for j in J}
    cw, ep = par["current_weight"], par["eps_tolerance"]
    pr = 1.0 / len(L)

    X = {a: f"x[{a}]" for a in I}
    P = {l: f"PortRet[{l}]" for l in L}
    p_co = {l: {P[l]: 1.0} for l in L}
    bar = {(j, l): 0.0 for j in J for l in L}
    for a, l, v in ar:
        fv = float(v)
        if fv:
            p_co[l][X[a]] = -fv
            bar[cl[a], l] += aw[a] * fv

    C = "continuous"
    variables = [{"name": X[a], "type": C, "lb": 0, "ub": None} for a in I]
    variables += [{"name": P[l], "type": C, "lb": None, "ub": None} for l in L]
    objective = {"sense": "max", "coefficients": {P[l]: pr for l in L}, "constant": 0.0}

    constraints = [{"name": "normal", "coefficients": {X[a]: 1.0 for a in I}, "sense": "=", "rhs": cw}]
    for l in L:
        idx_l = sum(bw[j] * bar[j, l] for j in J)
        constraints.append({"name": f"ret[{l}]", "coefficients": p_co[l], "sense": "=", "rhs": 0.0})
        constraints.append({"name": f"mad[{l}]", "coefficients": {P[l]: 1.0}, "sense": ">=", "rhs": idx_l - ep})

    return {"variables": variables, "objective": objective, "constraints": constraints}
