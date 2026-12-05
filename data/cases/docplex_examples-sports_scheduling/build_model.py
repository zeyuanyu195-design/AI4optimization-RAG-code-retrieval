def build_model():
    par = {r["parameter"]: int(float(r["value"])) for r in read_csv("data/parameters.csv")}
    n_div = par["nb_teams_in_division"]
    g_intra = par["nb_intra_divisional"]
    g_inter = par["nb_inter_divisional"]

    T = list(range(1, 2 * n_div + 1))
    n_weeks = (n_div - 1) * g_intra + n_div * g_inter
    W = list(range(1, n_weeks + 1))
    W1 = list(range(1, n_weeks // 2 + 1))
    h_min = float(n_weeks // 3)

    M = [(t1, t2) for t1 in T for t2 in T if t1 < t2]
    is_div = {(t1, t2): (t2 <= n_div or t1 > n_div) for t1, t2 in M}
    req = {m: float(g_intra if is_div[m] else g_inter) for m in M}
    inc = {t: [m for m in M if m[0] == t or m[1] == t] for t in T}
    inc_div = {t: [m for m in inc[t] if is_div[m]] for t in T}

    x = {(m, w): f"play[{m[0]},{m[1]},{w}]" for m in M for w in W}
    variables = [{"name": x[m, w], "type": "binary", "lb": 0, "ub": 1} for m in M for w in W]
    obj = {x[m, w]: float(w * w) for w in W for m in M if is_div[m]}

    rows = []
    for m in M:
        rows.append(({x[m, w]: 1.0 for w in W}, "=", req[m]))
    for w in W:
        for t in T:
            rows.append(({x[m, w]: 1.0 for m in inc[t]}, "=", 1.0))
    for w in W[:-1]:
        for m in M:
            rows.append(({x[m, w]: 1.0, x[m, w + 1]: 1.0}, "<=", 1.0))
    for t in T:
        rows.append(({x[m, w]: 1.0 for w in W1 for m in inc_div[t]}, ">=", h_min))

    constraints = [{"name": f"c{k}", "coefficients": c, "sense": s, "rhs": b} for k, (c, s, b) in enumerate(rows)]
    return {"variables": variables, "objective": {"sense": "max", "coefficients": obj, "constant": 0.0}, "constraints": constraints}
