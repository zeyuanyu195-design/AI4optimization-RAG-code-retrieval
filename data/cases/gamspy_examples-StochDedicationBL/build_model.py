def build_model():
    par = {k: float(v) for k, v in read_csv_rows("data/parameters.csv")[1:]}
    H, spread = par["horizon"], par["spread"]
    pe = read_csv_rows("data/periods.csv")[1:]
    T = [t for t, _ in pe]
    tau = {t: float(v) for t, v in pe}
    TB = [t for t in T if tau[t] < H]
    TB_set = set(TB)
    L = [l for (l,) in read_csv_rows("data/scenarios.csv")[1:]]
    bo = read_csv_rows("data/bonds.csv")[1:]
    I = [i for i, _ in bo]
    price = {i: float(p) for i, p in bo}
    srf = {(t, l): float(r) for t, l, r in read_csv_rows("data/short_rates.csv")[1:]}
    liab = {(t, l): float(v) for t, l, v in read_csv_rows("data/liabilities.csv")[1:]}
    sf = {(t, i, l): float(v) for t, i, l, v in read_csv_rows("data/bond_cashflows.csv")[1:]}

    vx = {i: f"x[{i}]" for i in I}
    vs = {(t, l): f"surplus[{t},{l}]" for t in T for l in L}
    vb = {(t, l): f"borrow[{t},{l}]" for t in TB for l in L}

    variables = (
        [{"name": "v0", "type": "continuous", "lb": None, "ub": None}]
        + [{"name": vx[i], "type": "continuous", "lb": 0, "ub": None} for i in I]
        + [{"name": vs[t, l], "type": "continuous", "lb": 0, "ub": None} for t in T for l in L]
        + [{"name": vb[t, l], "type": "continuous", "lb": 0, "ub": None} for t in TB for l in L]
    )

    constraints = []
    for idx, t in enumerate(T):
        tt = tau[t]
        p = T[idx - 1] if idx > 0 else None
        has_bor = t in TB_set
        for l in L:
            co = {vs[t, l]: -1.0}
            if tt == 0.0:
                co["v0"] = 1.0
                for i in I:
                    co[vx[i]] = -price[i]
            if tt > 0.0:
                for i in I:
                    fval = sf.get((t, i, l), 0.0)
                    if fval != 0.0:
                        co[vx[i]] = fval
                if p is not None:
                    r_prev = srf.get((p, l), 0.0)
                    co[vs[p, l]] = 1.0 + r_prev
                    if p in TB_set:
                        co[vb[p, l]] = -(1.0 + r_prev + spread)
            if has_bor:
                co[vb[t, l]] = 1.0
            rhs = liab.get((t, l), 0.0) if tt > 0.0 else 0.0
            constraints.append({"name": f"cf[{t},{l}]", "coefficients": co, "sense": "=", "rhs": rhs})

    return {
        "variables": variables,
        "objective": {"sense": "min", "coefficients": {"v0": 1.0}, "constant": 0},
        "constraints": constraints,
    }
