def build_model():
    par = {k: float(v) for k, v in read_csv_rows("data/parameters.csv")[1:]}
    c0, ctx, r_min = par["initial_cash"], par["prop_cost"], par["target_ratio"] - par["eps_tolerance"]
    T = [t for (t,) in read_csv_rows("data/periods.csv")[1:]]
    t0, t1, tend = T[0], T[1], T[-1]
    T_buy, T_sell = set(T[:-1]), set(T[1:])
    I = [i for (i,) in read_csv_rows("data/assets.csv")[1:]]
    sc = read_csv_rows("data/scenarios.csv")[1:]
    L = [l for l, _, _ in sc]
    br = {l: b for l, b, _ in sc}
    fl = {l: float(v) for l, _, v in sc}
    rc, liab = {}, {}
    for t, l, cy, lb in read_csv_rows("data/stage_scenarios.csv")[1:]:
        rc[t, l], liab[t, l] = float(cy), float(lb)
    yld = {(i, t, l): float(v) for i, t, l, v in read_csv_rows("data/asset_yields.csv")[1:]}

    vb = {(t, i, l): f"buy[{t},{i},{l}]" for t in T[:-1] for i in I for l in L}
    vh = {(t, i, l): f"hold[{t},{i},{l}]" for t in T[:-1] for i in I for l in L}
    vs = {(t, i, l): f"sell[{t},{i},{l}]" for t in T[1:] for i in I for l in L}
    vc = {(t, l): f"cash[{t},{l}]" for t in T for l in L}
    vw = {l: f"wealth[{l}]" for l in L}

    variables = (
        [{"name": vb[k], "type": "continuous", "lb": 0, "ub": None} for k in vb]
        + [{"name": vh[k], "type": "continuous", "lb": 0, "ub": None} for k in vh]
        + [{"name": vs[k], "type": "continuous", "lb": 0, "ub": None} for k in vs]
        + [{"name": vc[k], "type": "continuous", "lb": 0, "ub": None} for k in vc]
        + [{"name": vw[l], "type": "continuous", "lb": None, "ub": None} for l in L]
    )

    rows = []
    for idx, t in enumerate(T):
        p = T[idx - 1] if idx > 0 else None
        for l in L:
            for i in I:
                co = {}
                if t in T_buy:
                    co[vb[t, i, l]] = 1.0
                    co[vh[t, i, l]] = -1.0
                if t in T_sell:
                    co[vh[p, i, l]] = yld[i, p, l]
                    co[vs[t, i, l]] = -1.0
                rows.append((f"ainv[{t},{i},{l}]", co, "=", 0.0))
            cco = {vc[t, l]: -1.0}
            if t in T_buy:
                for i in I:
                    cco[vb[t, i, l]] = -1.0
            if t in T_sell:
                cco[vc[p, l]] = rc[p, l]
                for i in I:
                    cco[vs[t, i, l]] = 1.0 - ctx
            rhs = liab[t, l] - (c0 if t == t0 else 0.0)
            rows.append((f"cinv[{t},{l}]", cco, "=", rhs))

    for i in I:
        for l1, l2 in zip(L, L[1:]):
            rows.append((f"na0[{i},{l1}]", {vh[t0, i, l1]: 1.0, vh[t0, i, l2]: -1.0}, "=", 0.0))
            if br[l1] == br[l2]:
                rows.append((f"na1[{i},{l1}]", {vh[t1, i, l1]: 1.0, vh[t1, i, l2]: -1.0}, "=", 0.0))

    for l in L:
        rows.append((f"wdef[{l}]", {vw[l]: 1.0, vc[tend, l]: -1.0 / fl[l]}, "=", 0.0))
        rows.append((f"mad[{l}]", {vw[l]: 1.0}, ">=", r_min))

    return {
        "variables": variables,
        "objective": {"sense": "max", "coefficients": {vw[l]: 1.0 / len(L) for l in L}, "constant": 0},
        "constraints": [{"name": nm, "coefficients": c, "sense": s, "rhs": b} for nm, c, s, b in rows],
    }
