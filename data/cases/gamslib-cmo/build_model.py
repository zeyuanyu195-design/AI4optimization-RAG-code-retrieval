def build_model():
    pe, tr, pa = [read_csv_rows(f"data/{f}.csv")[1:] for f in ("periods", "tranches", "parameters")]
    par = {k: float(v) for k, v in pa}
    cg, nom, s, psa, d, minn, minm, ry, mmo, mpy, b0, rmp, sh_hi, sh_lo = [
        par[k] for k in "cg nom s psa d minn minm ry mmo mpy b0 rmp sh_hi sh_lo".split()
    ]
    K = len(pe) - 1
    T, exp = list(range(1, K + 1)), mpy / d
    I, Ntr, Mtr, cpn, yld, wlo, wup = [], [], [], {}, {}, {}, {}
    for i, isn, cp, yl, lo, up in tr:
        I.append(i)
        (Ntr if isn == "1" else Mtr).append(i)
        cpn[i], yld[i] = (1 + float(cp) / mpy) ** exp - 1, (1 + float(yl) / mpy) ** exp - 1
        wlo[i], wup[i] = float(lo) * d, float(up) * d

    age = (mmo - K * exp) / mpy
    cd, sd, yr = [(1 + u / mpy) ** exp - 1 for u in (cg, s, ry)]
    cmax, den = max(cpn.values()), 1 - (1 + cd) ** (-K)
    a, po = nom * cd / den, [nom * (1 - (1 + cd) ** (k - K)) / den for k in range(K + 1)]
    bv = {K: 0.0}
    for k in range(K - 1, -1, -1):
        bv[k] = (bv[k + 1] + a - sd * po[k]) / (1 + cmax)
    bvf = [1.0 if k == K or po[k] == 0 else min(bv[k] / po[k], 1.0) for k in range(K + 1)]
    pe_v, cf, prn, walp, psc, tpsc = [nom], {}, {}, {0: 0.0}, 0.0, 0.0
    for k in T:
        bk = b0 * (psa / 100) * min((k + age * d) / (d * rmp), 1.0)
        pe_v.append(pe_v[k - 1] * ((1 - bk) ** (1 / d)) * po[k] / po[k - 1])
        cf[k], prn[k] = (1 + cd - sd) * pe_v[k - 1] - pe_v[k], pe_v[k - 1] * bvf[k - 1] - pe_v[k] * bvf[k]
        psc, tpsc = psc + prn[k], tpsc + k * prn[k]
        walp[k] = tpsc / psc

    ZP = set((i, k) for i in I for k in range(K + 1) if not (i in Ntr and walp[k] > wup[i]))
    ZPT = [(i, k) for i in I for k in T if (i, k) in ZP]
    sump = sum(prn.values())
    bign, smalln, CT, BN = sh_hi * sump, sh_lo * sump, "continuous", "binary"
    sp = [(("x", i, k), CT, 0, 0 if (k == K or (k in T and (i, k + 1) not in ZP)) else None) for i in I for k in range(K + 1)]
    sp += [(("p", i, k), CT, 0 if i in Ntr else None, None) for i, k in ZPT] + [(("c", i, k), CT, 0, None) for i, k in ZPT]
    sp += [(("r", k), CT, 0, None) for k in T] + [(("y", i, k), CT, 0, None) for i in I for k in T]
    sp += [(("z", i, k), BN, 0, 1) for i, k in ZPT] + [(("tin", i), BN, 0, 1) for i in I]
    N = {v: str(v) for v, *_ in sp}
    V = [{"name": N[v], "type": tp, "lb": lo, "ub": hi} for v, tp, lo, hi in sp]
    obj = {**{N["c", i, k]: (1 + yld[i]) ** (-k) for i, k in ZPT}, **{N["r", k]: (1 + yr) ** (-k) for k in T}}
    rows = []
    for i, k in ZPT:
        rows += [({N["p", i, k]: 1, N["x", i, k - 1]: -1, N["x", i, k]: 1}, "=", 0), ({N["c", i, k]: 1, N["x", i, k - 1]: -cpn[i], N["p", i, k]: -1}, "=", 0)]
        rows += [({N["p", i, k]: 1, N["z", i, k]: -cf[k]}, "<=", 0)] * (i in Ntr) + [({N["y", i, k]: 1, **({N["y", i, k + 1]: -1} if k < K else {})}, ">=", 0)]
    for q, i in enumerate(I):
        rows += [({N["y", i, k]: 1, N["z", i, k]: -1, **({N["y", I[q - 1], k]: -1} if q else {})}, "=", 0) for k in T if (i, k) in ZP]
        rows += [({N["x", i, 0]: 1, N["tin", i]: -bign}, "<=", 0), ({N["x", i, 0]: 1, N["tin", i]: -smalln}, ">=", 0)]
    for k in T:
        rows.append(({**{N["p", n, k]: 1 for n in Ntr if (n, k) in ZP}, **{N["x", m, k - 1]: -cpn[m] for m in Mtr}, **{N["c", m, k]: 1 for m in Mtr}}, "=", prn[k]))
        rows += [({**{N["c", i, k]: 1 for i in I if (i, k) in ZP}, N["r", k]: 1}, "=", cf[k]), ({N["z", i, k]: 1 for i in I if (i, k) in ZP}, "=", 1)]
        for m in Mtr:
            rows += [({N["c", m, k]: 1, N["z", m, k]: -cf[k]}, "<=", 0), ({N["p", m, k]: 1, N["z", m, k]: -prn[k]}, "<=", 0)]
            rows += [({N["z", m, k]: 1}, "=", 1)] * (not any((n, k) in ZP for n in Ntr))
    for n in Ntr:
        tco = {N["p", n, k]: -k for k in T if (n, k) in ZP}
        rows += [({N["x", n, 0]: wlo[n], **tco}, "<=", 0), ({N["x", n, 0]: wup[n], **tco}, ">=", 0)]
    rows += [({N["tin", n]: 1 for n in Ntr}, ">=", minn), ({N["tin", m]: 1 for m in Mtr}, ">=", minm)]
    return {"variables": V, "objective": {"sense": "max", "coefficients": obj, "constant": 0}, "constraints": [{"name": f"c{i}", "coefficients": c, "sense": s, "rhs": r} for i, (c, s, r) in enumerate(rows)]}
