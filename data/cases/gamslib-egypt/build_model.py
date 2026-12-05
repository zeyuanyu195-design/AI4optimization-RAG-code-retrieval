def build_model():
 rg, rm, tf, cr, dm, crg, cz, czm, pa = [read_csv_rows(f"data/{f}.csv")[1:] for f in ("regions", "region_month", "transfers", "crops", "demand", "crop_region", "crop_zone", "crop_zone_month", "parameters")]
 p = {k: float(v) for k, v in pa}
 K, day, S = int(p["grid"]), p["day"], ("winter", "summer", "nili")
 R, zn, ar, fm, rn, vl = [], {}, {}, {}, {}, {}
 for r, z, a, f, *rv in rg:
  R.append(r); zn[r], ar[r], fm[r], (rn[0, r], rn[1, r], *vs) = z, float(a), float(f), [float(x) for x in rv]
  for s, v in zip(S, vs): vl[r, s] = v
 TM, wg, tc = list({t: 1 for _, t, _ in rm}), {(r, t): float(w) for r, t, w in rm}, {(r, q): float(c) for r, q, c in tf}
 trc, fd, lnd, lab, wt = {}, {}, {}, {}, {}
 for c, z, t, f in cz: trc[c, z], fd[c, z] = float(t), float(f)
 for c, z, t, d0, b0, w0 in czm:
  lnd[c, z, t], lab[c, z, t], wt[c, z] = float(d0), float(b0), wt.get((c, z), 0) + float(w0)
 C, CT, cp0, fg, sv, ls, nt, cd = [], [], {}, {}, {}, {}, {}, {}
 for c, cp, tf0, f0, vs, rto, *v in cr:
  o, b, l, pp, sp0, ms, ps, nf, pf = [float(x) for x in v]
  C.append(c); cp0[c], fg[c], sv[c], ls[c] = cp == "1", f0, vs, l; CT += [c] * (tf0 == "1")
  nt[c, 0], nt[c, 1], cd[c] = sp0, pp, (rto, o, b, ms + ps + nf * p["pnfl"] + pf * p["ppfl"])
 ub, yld, ncs = {}, {}, {}
 for c, r, y, i, u in crg:
  ub[c, r], yv = float(u), float(y)
  if yv:
   rto, o, b, m0 = cd[c]; yld[rto or c, c, r] = yv; ncs[c, r] = trc.get((c, zn[r]), 0) * p["ptrl"] + m0 - float(i) * b
   if o: yld["veg-oil", c, r] = yv * o
 CF = [c for c in C if any(fd.get((c, zn[r])) for r in R)]
 qs, sp = {}, []
 for c, b0, ip, ep, dc, ea, i0, x0 in dm:
  b0, q0, el = float(b0), float(dc), float(ea)
  sp += [((1, c), None, 0), ((2, c), None if i0 == "inf" else float(i0), -float(ip)), ((3, c), None if x0 == "inf" else float(x0), float(ep))]
  bt = b0 / q0 / el; al = b0 - bt * q0; h, lo = p["high"], p["low"]
  for g in range(K):
   q = ((h + g * (lo - h) / (K - 1)) * b0 - al) / bt; qs[c, g] = q; sp.append(((4, c, g), None, al * q + 0.5 * bt * q * q))
 sp += [((0, r, c), ub.get((c, r), 0) if cp0[c] else None, -ncs.get((c, r), 0)) for r in R for c in C] + [((5, r, c), None, 0) for r in R for c in CF] + [((6, c, r, q), None, -tc[r, q]) for c in CT for r, q in tc] + [((7, k, r), None, -p["prnut"]) for k in (0, 1) for r in R] + [((w, r, t), fm[r] * p["fsh"] if w == 9 else None, -(1 if w == 9 else p["tmult"]) * wg[r, t] * day) for r in R for t in TM for w in (8, 9)]
 N = {k: str(k) for k, _, _ in sp}
 rows = [({N[0, r, c]: wt[c, zn[r]] for r in R for c in C if wt.get((c, zn[r]))}, "<=", p["wcap"])]
 for c, *_ in dm:
  rows += [({N[1, c]: 1, **{N[0, r, d]: -yld[c, d, r] for r in R for d in C if (c, d, r) in yld}}, "<=", 0), ({N[1, c]: 1 - ls[c], N[2, c]: 1, N[3, c]: -1, **{N[4, c, g]: -qs[c, g] for g in range(K)}}, "=", 0), ({N[4, c, g]: 1 for g in range(K)}, "=", 1)]
 for r in R:
  z = zn[r]
  for t in TM:
   rows += [({N[0, r, c]: lnd[c, z, t] for c in C if lnd.get((c, z, t))}, "<=", ar[r]), ({**{N[0, r, c]: lab[c, z, t] / day for c in C if lab.get((c, z, t))}, N[8, r, t]: -1, N[9, r, t]: -1}, "<=", 0)]
  for s in S: rows.append(({N[0, r, c]: 1 for c in C if sv[c] == s}, "<=", vl[r, s] * p["vmult"]))
  for c in CF:
   fb = {N[5, r, c]: 1}
   if fd.get((c, z)): fb[N[0, r, c]] = -fd[c, z]
   if c in CT: fb.update({**{N[6, c, q, r]: -1 for q in R if (r, q) in tc}, **{N[6, c, r, q]: 1 for q in R if (r, q) in tc}})
   rows.append((fb, "=", 0))
  for k in (0, 1): rows.append(({**{N[5, r, c]: nt[c, k] * p["ps"] for c in CF if nt[c, k]}, N[7, k, r]: 1}, ">=", rn[k, r]))
  rows.append(({N[5, r, c]: p["grdf"] if fg[c] == "green" else -1 for c in CF if fg[c]}, "<=", 0))
 return {"variables": [{"name": N[k], "type": "continuous", "lb": 0, "ub": hi} for k, hi, _ in sp], "objective": {"sense": "max", "coefficients": {N[k]: v for k, _, v in sp if v}, "constant": p["totmd"]}, "constraints": [{"name": f"c{i}", "coefficients": c, "sense": s, "rhs": b} for i, (c, s, b) in enumerate(rows)]}
