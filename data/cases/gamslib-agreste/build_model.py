def build_model():
  lt, cr, yld, lim, tc, clb, lr, lld, llb, cb, crv, pa = [read_csv_rows(f"data/{f}.csv")[1:] for f in ("land_types", "crops", "crop_yields", "crop_limits", "technology_costs", "crop_labor", "livestock_rations", "livestock_land", "livestock_labor", "consumption_bundles", "crop_revenue_history", "parameters")]
  par = {k: float(v) for k, v in pa}
  wf, wt, wp, dpm = par["family_wage_per_month"], par["temp_wage_per_month"], par["perm_wage_per_year"], par["man_days_per_month"]
  vsc, wcbar, famlab = par["self_consumption_value"], par["working_capital_limit"], par["family_labor_limit"]
  lprice, vetpr, phi = par["livestock_price"], par["vet_cost_per_head"], par["risk_factor"]
  S, landc = [s for s, *_ in lt], {s: float(e) for s, e, *_ in lt}
  SC, dt = [s for s, _, ic, _ in lt if ic == "1"], {s: d for s, *_, d in lt if d != ""}
  C, prc, Cex = [c for c, *_ in cr], {c: float(p) for c, p, _ in cr}, [c for c, _, ex in cr if ex == "1"]
  y = {(p, c, s): float(v) for p, c, s, v in yld}
  P, TM, PS = list({p: 1 for p, *_ in clb}), list({m: 1 for _, m, _ in clb}), list({(p, s): 1 for p, _, s, _ in yld})
  ub = {(p, s): float(v) for p, s, v in lim}
  pc = {p: 0.0 for p in P}
  for p, _, v in tc:
    pc[p] += float(v)
  a = {p: 0.0 if any(y.get((p, c, s), 0) > 0 for c in Cex for s in S) else 1.0 for p in P}
  lab, llab = {(p, m): float(v) for p, m, v in clb}, {(m, r): float(v) for m, r, v in llb}
  R, rat, lio = [r for r, _ in lr], {r: float(v) for r, v in lr}, {(s, r): float(v) for s, r, v in lld}
  DR, cbndl = list({d: 1 for _, d, _ in cb}), {(c, d): float(v) for c, d, v in cb}
  TY, crev = list({t: 1 for _, t, _ in crv}), {(c, t): float(v) for c, t, v in crv}
  ravg = {c: sum(crev.get((c, t), 0) for t in TY) / len(TY) for c in C}
  dv = {(c, t): 1000 * prc[c] * (crev[c, t] / ravg[c] - 1) if ravg[c] > 0 else 0.0 for c in C for t in TY}
  vs = [(f"xc,{p},{s}", ub.get((p, s)), -pc[p]) for p, s in PS] + [(f"xl,{r}", None, lprice - rat[r] - vetpr) for r in R] + [(f"ls,{s}", None, 0.0) for s in dt]
  vs += [(f"sa,{c}", None, 1000 * prc[c]) for c in C] + [(f"co,{d}", None, vsc) for d in DR] + [("plab", None, -wp)]
  vs += [(f"fl,{m}", famlab, -wf / dpm) for m in TM] + [(f"tl,{m}", None, -wt / dpm) for m in TM]
  vs += [(f"{k},{t}", None, -phi / len(TY)) for t in TY for k in ("pd", "nd")]
  V = [{"name": n, "type": "continuous", "lb": 0, "ub": u} for n, u, _ in vs]
  rows = [({**({f"xc,{p},{s}": a[p] for p, ss in PS if ss == s and a[p]} if s in SC else {}), **({f"ls,{s}": 1} if s in dt else {}), **{f"ls,{sp}": -1 for sp, d in dt.items() if d == s}, **{f"xl,{r}": lio[s, r] for r in R if (s, r) in lio}}, "<=", landc[s]) for s in S]
  rows += [({f"sa,{c}": -1, **{f"xc,{p},{s}": y[p, c, s] / 1000 for p, s in PS if (p, c, s) in y}, **{f"co,{d}": -cbndl[c, d] for d in DR if (c, d) in cbndl}}, ">=", 0) for c in C]
  rows.append(({f"co,{d}": 1 for d in DR}, "=", 1))
  rows += [({f"fl,{m}": -1, f"tl,{m}": -1, "plab": -dpm, **{f"xc,{p},{s}": lab[p, m] for p, s in PS}, **{f"xl,{r}": llab[m, r] for r in R}}, "<=", 0) for m in TM]
  rows += [({f"pd,{t}": -1, f"nd,{t}": 1, **{f"sa,{c}": dv[c, t] for c in C if dv[c, t]}}, "=", 0) for t in TY]
  rows.append(({"plab": wp, **{f"xc,{p},{s}": pc[p] for p, s in PS if pc[p]}, **{f"xl,{r}": rat[r] + vetpr for r in R}, **{f"tl,{m}": wt / dpm for m in TM}}, "<=", wcbar))
  return {"variables": V, "objective": {"sense": "max", "coefficients": {n: c for n, _, c in vs if c}, "constant": 0}, "constraints": [{"name": f"c{i}", "coefficients": c, "sense": s, "rhs": b} for i, (c, s, b) in enumerate(rows)]}
