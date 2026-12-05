def build_model():
    ts, ms, cs_i, id_i, sg, pa = [read_csv_rows(f"data/{f}.csv")[1:] for f in ("time_slices", "stages", "constant_intervals", "idle_intervals", "lfc_segments", "parameters")]
    par = {k: float(v) for k, v in pa}
    T, M, nS, nI = [t for t, _ in ts], [m for (m,) in ms], len(cs_i), len(id_i)
    nT, PF = len(T), {t: float(v) for t, v in ts}
    dmax, dh, pmax, pref = max(PF.values()), par["slice_hours"], par["pPPMax"], par["pLFCref"]
    ipl = {T[k]: float(par["peak_start_ord"] <= k + 1 <= par["peak_end_ord"]) for k in range(nT)}
    B = [b for b, _, _ in sg]
    eb, cv = {b: float(ey) / par["days_per_year"] for b, ey, _ in sg}, {b: float(c) for b, _, c in sg}
    cs = {B[0]: 0.0, B[1]: cv[B[0]] * eb[B[0]]}
    for j in range(2, len(B)):
        cs[B[j]] = cs[B[j - 1]] + cv[B[j - 1]] * (eb[B[j - 1]] - eb[B[j - 2]])
    C = "continuous"
    pk = ["cPP", "cSM", "cLFC", "E"] + [(w, t) for w in ("p", "s", "u", "q") for t in T] + [("y", b) for b in B]
    sp = [(k, C, 0, None) for k in pk] + [(("r", t), C, 0, pref) for t in T] + [(("d", m, t), "binary", 0, 1) for m in M for t in T] + [(("mu", b), "binary", 0, 1) for b in B] + [("al", "integer", 0, dmax), ("be", "integer", 0, dmax)]
    N = {k: str(k) for k, *_ in sp}
    V = [{"name": N[k], "type": tp, "lb": lo, "ub": hi} for k, tp, lo, hi in sp]
    rows = [({"cPP": 1, **{N["p", t]: -par["cPPvar"] * dh for t in T}}, "=", 0), ({"cSM": 1, "al": -par["base_contract_hours"] * par["cBL"], "be": -par["peak_contract_hours"] * par["cPL"]}, "=", 0)]
    for t in T:
        rows += [(({N["p", t]: 1, N["q", t]: 1, N["r", t]: 1}, "=", PF[t])), (({N["p", t]: 1, **{N["d", M[k], t]: -pmax * par["stage_fraction_step"] * (k + 1 + par["stage_fraction_offset"]) for k in range(1, len(M))}}, "=", 0)), (({N["d", m, t]: 1 for m in M}, "=", 1)), (({N["q", t]: 1, "al": -1, **({"be": -1} if ipl[t] else {})}, "=", 0))]
    for k in range(1, nT):
        tc, tp = T[k], T[k - 1]
        rows.append(({N["u", tc]: 1, N["d", M[0], tp]: -1, N["d", M[0], tc]: 1}, ">=", 0))
        for m in M:
            rows += [(({N["s", tc]: 1, N["d", m, tc]: -1, N["d", m, tp]: 1}, ">=", 0)), (({N["s", tc]: 1, N["d", m, tp]: -1, N["d", m, tc]: 1}, ">=", 0))]
    rows.append(({N["u", T[0]]: 1, N["d", M[0], T[0]]: 1}, ">=", 0))
    for w, nW in (("s", nS), ("u", nI)):
        for k in range(nT - nW + 1):
            rows.append(({N[w, T[k + s]]: 1 for s in range(1, nW + 1) if k + s < nT}, "<=", 1))
    rows += [({"cLFC": 1, **{N["mu", b]: -cs[b] for b in B if cs[b]}, **{N["y", b]: -cv[b] for b in B}}, "=", 0), ({"E": 1, **{N["r", t]: -dh for t in T}}, "=", 0), ({N["mu", b]: 1 for b in B}, "=", 1), ({"E": 1, **{N["mu", B[j]]: -eb[B[j - 1]] for j in range(1, len(B))}, **{N["y", b]: -1 for b in B}}, "=", 0), ({N["y", B[0]]: 1, N["mu", B[0]]: -eb[B[0]]}, "<=", 0)]
    for j in range(1, len(B)):
        rows.append(({N["y", B[j]]: 1, N["mu", B[j]]: -(eb[B[j]] - eb[B[j - 1]])}, "<=", 0))
    return {"variables": V, "objective": {"sense": "min", "coefficients": {"cPP": 1, "cSM": 1, "cLFC": 1}, "constant": 0}, "constraints": [{"name": f"c{i}", "coefficients": c, "sense": s, "rhs": b} for i, (c, s, b) in enumerate(rows)]}
