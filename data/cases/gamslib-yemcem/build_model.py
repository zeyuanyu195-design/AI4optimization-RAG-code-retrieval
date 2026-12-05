def build_model():
  pl, mk, un, cu, ic, io, cm, ks, pe, rd, fx, pa = [read_csv_rows(f"data/{f}.csv")[1:] for f in ("plants", "markets", "productive_units", "capacity_use", "initial_capacity", "io_coefficients", "commodities", "kiln_sizes", "periods", "road_links", "committed_expansions", "parameters")]
  par = {k: float(v) for k, v in pa}
  site, klim = {p: float(s) for p, s, _ in pl}, {p: float(l) for p, _, l in pl}
  I, dd = list(site), {m: float(s) for m, s in mk}
  J, fc = list(dd), {u: float(f) for u, *_, f in un}
  M, sz = list(fc), {s: float(c) for s, c in ks}
  S = list(sz)
  MS, MP, inv_ms, inv_mp = [], [], {}, {}
  for u, rc, rs, e, _ in un:
    rc, rs, e = float(rc), float(rs), float(e)
    if e == 1:
      MP.append(u)
      inv_mp[u] = rc / rs
    else:
      MS.append(u)
      inv_ms.update({(u, s): rc * (sz[s] / rs) ** e for s in S})
  P = list({p: 1 for _, p, _ in cu})
  b, k0, a = ({(x, y): float(v) for x, y, v in tbl} for tbl in (cu, ic, io))
  pd = {c: float(v) for c, r, v in cm if r == "local"}
  CI = [c for c, r, _ in cm if r == "imported_intermediate"]
  CF = [c for c, r, _ in cm if r == "final"]
  rc = {p: -sum(a.get((cr, p), 0) * pd[cr] for cr in pd) for p in P}
  pc = par["import_price_cement"]
  pv = {"cement": pc, "clinker": par["clinker_import_price_ratio"] * pc, "fuel": par["import_price_fuel"]}
  T = [p for p, _ in pe]
  ot = {t: k + 1 for k, t in enumerate(T)}
  TE = [p for p, ex in pe if ex == "1"]
  rho = par["discount_rate"]
  sig = rho / (1 - (1 + rho) ** -par["unit_life_years"])
  mid = {t: par["midyear_origin"] + par["years_per_period"] * ot[t] for t in T}
  dl = {t: (1 + rho) ** (par["discount_base_year"] - mid[t]) for t in T}
  cd = {tp: sum(dl[t] for t in T if ot[tp] <= ot[t]) for tp in TE}
  g = 1 + par["demand_growth"]
  dem = {(j, t): par["base_demand"] * g ** (mid[t] - par["demand_base_year"]) * dd[j] / 100 for j in J for t in T}
  wd = {(o, d): float(km) * float(cf) for o, d, km, cf in rd}
  tc, cr, ir = par["transport_terminal_cost"], par["cement_transport_rate"], par["intermediate_transport_rate"]
  wk = 1 + par["working_capital_months_fraction"] * par["working_capital_rate"]
  eb, vb, cb = par["export_limit"], par["cement_import_limit"], par["clinker_import_limit"]
  rexp, fm = par["export_revenue_per_ton"], par["fuel_transport_multiplier"]
  vs, rows = [], []
  for t in T:
    dt, act = dl[t] * 0.001, [tp for tp in TE if ot[tp] <= ot[t]]
    vs += [(f"z,{p},{i},{t}", 0, dt * wk * rc[p]) for p in P for i in I]
    for c in CF:
      vs += [(f"e,{c},{i},{t}", 0, dt * (tc + cr * wd[i, "port"] - rexp)) for i in I]
      vs += [(f"x,{c},{i},{j},{t}", 0, dt * (tc + cr * wd[i, j])) for i in I for j in J]
      for j in J:
        nv = f"v,{c},{j},{t}"
        vs.append((nv, 0, dt * (tc + cr * wd["port", j] + wk * pv[c])))
        rows.append(({**{f"x,{c},{i},{j},{t}": 1 for i in I}, nv: 1}, ">=", dem[j, t]))
    vs += [(f"vi,{c},{i},{t}", 0, dt * ((tc + ir * wd[i, "port"]) * (fm if c == "fuel" else 1) + wk * pv[c])) for c in CI for i in I]
    rows += [({f"e,{c},{i},{t}": 1 for c in CF for i in I}, "<=", eb), ({f"v,{c},{j},{t}": 1 for c in CF for j in J}, "<=", vb), ({f"vi,clinker,{i},{t}": 1 for i in I}, "<=", cb)]
    for c in CF + CI:
      for i in I:
        co = {f"z,{p},{i},{t}": a[c, p] for p in P if a.get((c, p), 0)}
        if c in CI:
          co[f"vi,{c},{i},{t}"] = 1
        if c in CF:
          co.update({**{f"x,{c},{i},{j},{t}": -1 for j in J}, f"e,{c},{i},{t}": -1})
        rows.append((co, ">=", 0))
    for m in M:
      for i in I:
        rows.append(({**{f"z,{p},{i},{t}": b[m, p] for p in P if b.get((m, p), 0)}, **{f"h,{m},{i},{tp}": -1 for tp in act}}, "<=", k0.get((m, i), 0)))
  for te in TE:
    for m in M:
      for i in I:
        nh = f"h,{m},{i},{te}"
        vs.append((nh, 0, cd[te] * (0.001 * wk * fc[m] + (sig * site[i] * inv_mp[m] if m in MP else 0))))
        if m in MS:
          vs += [(f"y,{m},{i},{s},{te}", 1, cd[te] * sig * site[i] * inv_ms[m, s]) for s in S]
          rows += [({**{f"y,{m},{i},{s},{te}": -sz[s] for s in S}, nh: 1}, "=", 0), ({f"y,{m},{i},{s},{te}": 1 for s in S}, "<=", 1)]
  for u, p, s, te in fx:
    rows.append(({f"y,{u},{p},{s},{te}": 1}, "=", 1))
  for i in I:
    rows.append(({f"h,{m},{i},{te}": 1 for m in MS for te in TE}, "<=", klim[i] - sum(k0.get((m, i), 0) for m in MS)))
  V = [{"name": n, "type": "binary" if b else "continuous", "lb": 0, "ub": 1 if b else None} for n, b, _ in vs]
  const = sum(dl.values()) * wk * 0.001 * sum(fc[m] * k0.get((m, i), 0) for i in I for m in M)
  return {"variables": V, "objective": {"sense": "min", "coefficients": {n: c for n, _, c in vs}, "constant": const}, "constraints": [{"name": f"c{k}", "coefficients": c, "sense": s, "rhs": r} for k, (c, s, r) in enumerate(rows)]}
