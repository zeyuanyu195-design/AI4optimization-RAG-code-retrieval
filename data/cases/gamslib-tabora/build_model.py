def build_model():
    pe, ag, mo, an, crp, lr, pa = [read_csv_rows(f"data/{f}.csv")[1:] for f in ("periods", "tree_ages", "months", "annuli", "crops", "labor_requirements", "parameters")]
    T, I = [p for (p,) in pe], [i for (i,) in an]
    A, yv = [a for a, _ in ag], {a: float(y) for a, y in ag}
    M, MC = [m for m, _ in mo], [m for m, f in mo if f == "1"]
    mcs = set(MC)
    C = [c for c, *_ in crp]
    cc, yc, cr = {c: float(k) for c, k, _, _ in crp}, {c: float(y) for c, _, y, _ in crp}, {c: float(y) * float(p) for c, _, y, p in crp}
    ld = {(u, m): float(v) for u, m, v in lr}
    p = {k: float(v) for k, v in pa}
    nf, tob, sr, wd, ws, whd = p["nfam"], p["tob"], p["sr"], p["width"], p["ws"], p["whd"]
    tr, tc, wrc, dwr, yw, rho, matr, S = p["tr"], p["tc"], p["wrc"], p["dwr"], p["yw"], p["rho"], p["matr"], p["currency_scale"]
    nT, nA = len(T), len(A)
    dmz, wr = p["fdmaize"] * nf, tob * wrc + dwr * nf
    dt = {T[k]: (1 + rho) ** -(k + 1) for k in range(nT)}
    da = {A[j]: (1 + rho) ** -(j + 1) for j in range(nA)}
    vr = {T[k]: tr * sr * sum(yv[A[j]] * da[A[j]] for j in range(nA) if k + j + 2 > nT) for k in range(nT)}
    ds = {I[k]: sr - wd / 2 + wd * (k + 1) for k in range(len(I))}
    fa = {i: p["ha_per_km2"] * p["pi_approx"] * ds[i] * wd for i in I}
    lab = {m: nf * (p["sfam"] * p["wdm"] - ld.get(("other", m), 0)) for m in M}
    lw = {i: yw * p["labwc"] * whd / (whd - 2 * ds[i] / ws) for i in I}

    pk = [("w", t, i) for t in T for i in I] + [("v", t) for t in T] + [("x", t, c) for t in T for c in C] + [("lc", t, m) for t in T for m in MC]
    sp = [(k, "continuous", 0, None) for k in pk] + [(("mat", t), "continuous", 0, tob if t == T[0] else None) for t in T]
    sp += [((u, t), "continuous", None, None) for u in ("rev", "cost") for t in T]
    N = {k: str(k) for k, *_ in sp}
    V = [{"name": N[k], "type": tp, "lb": lo, "ub": hi} for k, tp, lo, hi in sp]
    obj = {**{N["rev", t]: dt[t] for t in T}, **{N["cost", t]: -dt[t] for t in T}, **{N["v", t]: dt[t] * vr[t] / S for t in T if vr[t]}}

    rows = [({N["w", t, i]: 1 for t in T}, "<=", fa[i]) for i in I]
    for k, t in enumerate(T):
        wb = {**{N["w", t, i]: yw for i in I}, **{N["v", T[k - j - 1]]: yv[A[j]] for j in range(nA) if k > j and yv[A[j]]}, N["x", t, "tobacco"]: -wrc}
        rows.append((wb, ">=", dwr * nf))
        for m in M:
            cm = {}
            if ld.get(("timber-1", m)):
                cm[N["v", t]] = ld["timber-1", m]
            if k and ld.get(("timber-2", m)):
                cm[N["v", T[k - 1]]] = ld["timber-2", m]
            cm.update({N["x", t, c]: ld[c, m] for c in C if ld.get((c, m))})
            if m in mcs:
                cm[N["lc", t, m]] = 1
            if cm:
                rows.append((cm, "<=", lab[m]))
        cw = {**{N["lc", t, m]: 1 for m in MC}, **{N["w", t, i]: -lw[i] for i in I}, **{N["v", T[k - j - 1]]: -p["labvc"] * yv[A[j]] for j in range(nA) if k > j and yv[A[j]]}}
        rows.append((cw, "=", 0))
        rows.append(({N["x", t, "maize"]: yc["maize"], N["mat", t]: yc["maize"] * matr}, ">=", dmz))
        ct = {N["v", T[k + nT - j - 1]]: yv[A[j]] for j in range(nA) if 0 <= k + nT - j - 1 < nT and yv[A[j]]}
        if ct:
            rows.append((ct, "<=", wr))
        if k:
            rows.append(({N["mat", t]: 1, N["x", T[k - 1], "tobacco"]: -1}, "<=", 0))
        rows.append(({N["mat", t]: 1, N["x", t, "maize"]: -1}, "<=", 0))
        rows.append(({N["rev", t]: 1, N["mat", t]: -matr * cr["maize"] / S, **{N["x", t, c]: -cr[c] / S for c in C}}, "=", 0))
        rows.append(({N["cost", t]: 1, N["v", t]: -tc / S, **{N["x", t, c]: -cc[c] / S for c in C}, **{N["lc", t, m]: -p["resw"] * whd / S for m in MC}, **{N["w", t, i]: -tr * yw * ds[i] / S for i in I}}, "=", 0))

    return {"variables": V, "objective": {"sense": "max", "coefficients": obj, "constant": 0}, "constraints": [{"name": f"c{i}", "coefficients": c, "sense": s, "rhs": b} for i, (c, s, b) in enumerate(rows)]}
