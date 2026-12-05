def build_model():
    sc, rs, cp, pa, pe, io, ru, iv = [read_csv_rows(f"data/{f}.csv")[1:] for f in ("sectors", "resources", "capacity_units", "parameters", "periods", "io_matrix", "resource_use", "investment_costs")]
    par = {k: float(v) for k, v in pa}
    PE = [p for (p,) in pe]
    al, cb, IM, IE, INC = {}, {}, [], [], []
    for s, q, d, im, ie, inc in sc:
        al[s], cb[s] = float(q), float(d)
        IM += [s] * (im == "1")
        IE += [s] * (ie == "1")
        INC += [s] * (inc == "1")
    I = list(al)
    fn, rb = {r: f == "1" for r, f, _ in rs}, {r: float(b) for r, _, b in rs}
    R = list(rb)
    a, u = {(i, j): float(v) for i, j, v in io}, {(i, r): float(v) for i, r, v in ru}
    kb = {(i, n): float(b) for i, n, b, _ in cp}
    IN, km = list(kb), {i: float(b) for i, _, b, m in cp if m == "1"}
    fx, pp = {(i, n, r): float(f) for i, n, r, f, _ in iv}, {(i, n, r): float(p) for i, n, r, _, p in iv}
    ES = [(i, n) for i, n in IN if any(fx[i, n, r] > 0 for r in R)]
    rh, cm, C = par["discount_rate"], par["min_consumption_increase"], "continuous"
    x0 = {}
    for i in I:
        x0[i] = (al[i] - sum(a.get((i, j), 0) * x0[j] for j in x0)) / a[i, i]
    aic = {(i, n, r): fx[i, n, r] / (par["reference_capacity_use"] * x0[i]) + pp[i, n, r] for i, n in IN for r in R}
    ar = {r: sum(aic[i, n, r] * x0[i] for i, n in IN) for r in R}
    base, term, T, TB = PE[0], PE[-1], PE[1:], PE[:-1]
    nT, b = len(T), 1 / (1 + rh)
    d1, d3, d8 = [b ** (nT + o) / (1 - b) for o in (0, par["vc3_start_offset"], par["vc8_start_offset"])]
    pk = [("x", t, i) for t in T for i in I] + [("m", t, i) for t in T for i in IM] + [("e", t, i) for t in T for i in IE]
    pk += [("v", t, i, n) for t in TB for i, n in IN] + [("ke8", i, n) for i, n in IN] + [("c", t) for t in T] + [("ufe", t) for t in TB] + [("ms", t) for t in PE] + ["vr", "vc3", "vc8", "vc"]
    sp = [(k, C, 0, None) for k in pk] + [(("ke3", i, n), C, 0, par["first_excess_capacity_years"] * cm * x0[i]) for i, n in IN]
    sp += [(("f", t, i, n), "binary", 0, 1) for t in TB for i, n in ES] + [(("d", t), C, None, par["debt_limit"]) for t in TB]
    sp += [(("k", t, i, n), C, kb[i, n] if t == base else None, kb[i, n] if t == base else None) for t in PE for i, n in IN]
    N = {k: str(k) for k, *_ in sp}
    V = [{"name": N[k], "type": tp, "lb": lo, "ub": hi} for k, tp, lo, hi in sp]
    obj = {**{N["c", t]: b ** (h + 1) for h, t in enumerate(T)}, "vr": d1, "vc3": d3, "vc8": d8, "vc": d1}
    rows = []
    for t in T:
        for i in I:
            co = {**{N["x", t, j]: a[i, j] for j in I if (i, j) in a}, N["c", t]: -al[i]}
            if i in IM:
                co[N["m", t, i]] = 1
            if i in IE:
                co[N["e", t, i]] = -1
            rows.append((co, "=", cb[i]))
        for i, n in IN:
            rows.append(({N["x", t, i]: 1, N["k", t, i, n]: -1}, "<=", 0))
    for i, n in IN:
        rows.append(({N["ke3", i, n]: 1, N["ke8", i, n]: 1, N["k", term, i, n]: -1, N["x", term, i]: 1}, "=", 0))
        for p, t in zip(TB, T):
            rows.append(({N["k", t, i, n]: 1, N["k", p, i, n]: -1, N["v", p, i, n]: -1}, "=", 0))
    for t in TB:
        for i, n in ES:
            rows.append(({N["v", t, i, n]: 1, N["f", t, i, n]: -par["max_plant_size"]}, "<=", 0))
    for h, t in enumerate(PE):
        p = PE[h - 1]
        for r in R:
            co = {N["ms", t]: 1 if fn[r] else -par["domestic_value_of_converted_fx"]}
            if t != base:
                co.update({**{N["x", t, i]: u[i, r] for i in I if (i, r) in u}, N["d", p]: 1 + rh})
                if fn[r]:
                    co.update({**{N["m", t, i]: 1 for i in IM}, **{N["e", t, i]: -1 for i in IE}, N["ufe", p]: -1})
            if t != term:
                co.update({**{N["v", t, i, n]: pp[i, n, r] for i, n in IN}, **{N["f", t, i, n]: fx[i, n, r] for i, n in ES if fx[i, n, r]}, N["d", t]: -1})
                if fn[r]:
                    co[N["ufe", t]] = 1
            if t == term:
                co["vr"] = ar[r]
            rows.append((co, "<=", rb[r] if t == base else 0))
    for r in R:
        rows.append(({**{N[w, i, n]: aic[i, n, r] for w in ("ke3", "ke8") for i, n in IN}, "vc3": -ar[r], "vc8": -ar[r]}, ">=", 0))
    for p, t in zip(T, T[1:]):
        rows.append(({N["c", t]: 1, N["c", p]: -1}, ">=", cm))
        for i in INC:
            rows.append(({N["x", t, i]: 1, N["x", p, i]: -1}, ">=", 0))
    for i in I:
        rows.append(({**{N["x", term, j]: a[i, j] for j in I if (i, j) in a}, "vc": -al[i]}, ">=", sum(a[i, j] * km[j] for j in I if (i, j) in a)))
    return {"variables": V, "objective": {"sense": "max", "coefficients": obj, "constant": 0}, "constraints": [{"name": f"c{i}", "coefficients": c, "sense": s, "rhs": b} for i, (c, s, b) in enumerate(rows)]}
