def build_model():
    cm, ind, cs, iof, oa, ex, pa = [
        read_csv_rows(f"data/{f}.csv")[1:]
        for f in ("commodities", "industries", "demands", "io_flows", "outputs", "exogenous", "parameters")
    ]
    par = {k: float(v) for k, v in pa}
    D, M = "domestic", "imported"
    S = [D, M]
    C, gm = [c for c, _ in cm], {c: float(g) for c, g in cm}
    I, wl, lb, kp = [i for i, *_ in ind], {i: float(w) for i, w, _, _ in ind}, {i: float(l0) for i, _, l0, _ in ind}, {i: float(k0) for i, _, _, k0 in ind}
    fam, ex0, dty, ep = {}, {}, {}, {}
    for c, s, fm, xp, dt, es in cs:
        fam[c, s], ex0[c, s], dty[c, s], ep[c, s] = float(fm), float(xp), float(dt), float(es)
    io, Q = {(c, s, i): float(v) for c, s, i, v in iof}, {(c, i): float(v) for c, i, v in oa}
    fx = {g if idx == "" else (g, idx): float(v) for g, idx, v in ex}

    amt = {i: sum(io[c, s, i] for c in C for s in S) + lb[i] + kp[i] for i in I}
    tot = {(c, s): sum(io[c, s, i] for i in I) + fam[c, s] + ex0[c, s] + dty[c, s] for c in C for s in S}
    net = {(c, s): tot[c, s] - dty[c, s] for c in C for s in S}
    al = {(c, s, i): io[c, s, i] / sum(io[c, sp, i] for sp in S) for c in C for s in S for i in I}
    ak = {i: kp[i] / (lb[i] + kp[i]) for i in I}
    ae = {(c, s): fam[c, s] / sum(fam[c, sp] for sp in S) for c in C for s in S}
    ft, el, ml = sum(fam.values()), sum(ex0.values()), sum(tot[c, M] for c in C)
    sb = {(c, s): fam[c, s] / ft for c in C for s in S}
    m = {(c, i): Q[c, i] / sum(Q[c, ip] for ip in I) for c in C for i in I}
    r = {(c, i): Q[c, i] / sum(Q[cp, i] for cp in C) for c in C for i in I}
    nm, nx = {c: tot[c, M] / ml for c in C}, {c: ex0[c, D] / sum(ex0[cp, D] for cp in C) for c in C}

    sc0 = ("b", "cr", "et", "l", "mt", "pc", "phi", "w", "ws", "ye")
    ks = (list(sc0) + [(g, c) for g in ("df", "e", "px", "pm", "t", "v") for c in C]
          + [(g, i) for g in ("k", "kappa", "li", "pk", "z") for i in I]
          + [(g, c, s) for g in ("cn", "p") for c in C for s in S]
          + [("q", c, i) for c in C for i in I] + [("x", c, s, i) for c in C for s in S for i in I])
    N = {k: k if k in sc0 else str(k) for k in ks}
    P = {(c, s): N["p", c, s] for c in C for s in S}
    V = [{"name": N[k], "type": "continuous", "lb": fx.get(k), "ub": fx.get(k)} for k in ks]

    rows = []
    for c in C:
        for s in S:
            rows.append(({N["cn", c, s]: 1, "ye": -ep[c, s],
                          **{P[cp, sp]: ep[c, s] * sb[cp, sp] - ((ae[cp, sp] - (s == sp)) if c == cp else 0) for cp in C for sp in S}}, "=", 0))
        rows += [
            ({N["px", c]: 1, N["e", c]: gm[c], N["df", c]: -1}, "=", 0),
            ({P[c, D]: 1, N["px", c]: -1, N["v", c]: -1, "phi": -1}, "=", 0),
            ({P[c, M]: 1, N["pm", c]: -1, N["t", c]: -1, "phi": -1}, "=", 0),
            ({**{N["q", c, i]: m[c, i] for i in I}, **{N["x", c, D, i]: -io[c, D, i] / net[c, D] for i in I},
              N["cn", c, D]: -fam[c, D] / net[c, D], N["e", c]: -ex0[c, D] / tot[c, D]}, "=", 0),
        ]
    for i in I:
        for c in C:
            rows.append(({N["q", c, i]: 1, N["z", i]: -1, **{P[cp, D]: r[cp, i] - (cp == c) for cp in C}}, "=", 0))
            for s in S:
                rows.append(({N["x", c, s, i]: 1, N["z", i]: -1, **{P[c, sp]: (sp == s) - al[c, sp, i] for sp in S}}, "=", 0))
        rows += [
            ({N["k", i]: 1, N["z", i]: -1, N["pk", i]: 1 - ak[i], "w": ak[i] - 1}, "=", 0),
            ({N["li", i]: 1, N["z", i]: -1, "w": ak[i], N["pk", i]: -ak[i]}, "=", 0),
            ({**{P[c, sp]: (r[c, i] if sp == D else 0) - io[c, sp, i] / amt[i] for c in C for sp in S},
              N["pk", i]: -kp[i] / amt[i], "w": -lb[i] / amt[i]}, "=", 0),
            ({N["k", i]: 1, N["kappa", i]: -1}, "=", 0),
        ]

    rows += [
        ({"l": -1, **{N["li", i]: wl[i] for i in I}}, "=", 0),
        ({"mt": 1, **{N["pm", c]: -nm[c] for c in C}, **{N["cn", c, M]: -nm[c] * fam[c, M] / net[c, M] for c in C},
          **{N["x", c, M, i]: -nm[c] * io[c, M, i] / net[c, M] for c in C for i in I}}, "=", 0),
        ({"et": 1, **{N["px", c]: -nx[c] for c in C}, **{N["e", c]: -nx[c] for c in C}}, "=", 0),
        ({"b": 1, "et": -el / 100, "mt": ml / 100}, "=", 0),
        ({"pc": 1, **{P[c, s]: -sb[c, s] for c in C for s in S}}, "=", 0),
        ({"w": 1, "pc": -par["theta"], "ws": -1}, "=", 0),
        ({"cr": 1, "ye": -1, "pc": 1}, "=", 0),
        ({"pc": 1}, "<=", par["pc_upper"]),
    ]
    return {"variables": V, "objective": {"sense": "min", "coefficients": {"pc": 1}, "constant": 0},
            "constraints": [{"name": f"c{n}", "coefficients": co, "sense": s, "rhs": b} for n, (co, s, b) in enumerate(rows)]}
