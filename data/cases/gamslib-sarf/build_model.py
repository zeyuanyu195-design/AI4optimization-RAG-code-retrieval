def build_model():
 pe, eq, tc, cr, st, cs, at, bt, lr, pa = [read_csv_rows(f"data/{f}.csv")[1:] for f in ("periods", "equipment", "technologies", "crops", "irrigation_stress", "crop_schedules", "task_schedule", "task_profile", "labor_requirements", "parameters")]
 T, p = [t for (t,) in pe], {k: float(v) for k, v in pa}
 nT, rho, L, U = len(T), p["rho"], p["land"], p["scale"]
 MN, M, N, op, av, cap = [], [], [], {}, {}, {}
 for u, im, ip, c, lf, o, a in eq:
  MN.append(u); lf, c = float(lf), float(c)
  if u not in ("self-prop", "manual"): M += [u] * (im == "1"); N += [u] * (ip == "1")
  op[u], av[u], cap[u] = float(o), float(a), c * rho * (1 + rho) ** lf / ((1 + rho) ** lf - 1) if lf > 0 else 0
 tech = {(g, m, n): float(h) for g, m, n, h in tc}
 G, oc = list({g: 1 for g, _, _ in tech}), {k: (op[k[1]] + op[k[2]]) * h / U for k, h in tech.items()}
 C, pm, ag, ta, pc, y0, w0 = [], {}, {}, {}, {}, {}, {}
 for c, sd, ft, hb, ps, cl, tj, pr, ny, nw in cr:
  C.append(c); pm[c] = float(sd) + float(ft) + float(hb) + float(ps)
  ag[c], ta[c], pc[c], y0[c], w0[c] = L * float(cl), float(tj), float(pr), float(ny), float(nw)
 CW = [(c, w) for c, w, ym, _ in st if float(ym) * y0[c] > 0]
 yld, wat = {(c, w): y0[c] * float(ym) for c, w, ym, _ in st}, {(c, w): w0[c] * float(wm) for c, w, _, wm in st}
 CS, lu, tr = [], {}, {}
 for c, s, s0, e0 in cs:
  CS.append((c, s)); s0, e0 = int(s0), int(e0)
  for k in range((nT + e0 - s0) % nT + 1): lu[c, T[(s0 - 1 + k) % nT], s] = 1
 atm, btm, lreq = {(c, g, s): int(tp) for c, g, s, tp in at}, {(c, g, s, t): float(v) for c, g, s, t, v in bt}, {(c, s, t): float(h) for c, s, t, h in lr}
 for g in G:
  for k, t in enumerate(T):
   for c, s in CS:
    v = (atm.get((c, g, s)) == k + 1) + btm.get((c, g, s, t), 0)
    if v: tr[g, t, c, s] = v * (ta[c] * y0[c] if g == "transport" else 1)
 TP = {(g, t) for g, t, _, _ in tr}
 HT = [t for g, t in TP if g == "harvest-c"]
 TP.update([("spray", t) for t in HT])
 TK = [(g, t, m, n) for g in G for t in T if (g, t) in TP for g2, m, n in tech if g2 == g]
 sp = [(("xc", c, s), 0, None) for c, s in CS] + [(("xw", c, w), 0, None) for c, w in CW] + [("aw", 0, p["max_water"])] + [(("sl", c), p["min_wheat"] if c == "wheat" else 0, None) for c in C] + [(("tk", *q), 0, None) for q in TK] + [(("eq", u), 0, None) for u in MN] + [(("em", t), 0, None) for t in T]
 VN = {k: str(k) for k, *_ in sp}
 V = [{"name": VN[k], "type": "continuous", "lb": lo, "ub": hi} for k, lo, hi in sp]
 obj = {**{VN["sl", c]: pc[c] for c in C}, **{VN["xc", c, s]: -pm[c] for c, s in CS}, "aw": -p["watercost"], **{VN["em", t]: -p["lcost"] for t in T}, **{VN["tk", *q]: -oc[q[0], q[2], q[3]] for q in TK if oc[q[0], q[2], q[3]]}, **{VN["eq", u]: -cap[u] for u in MN if cap[u]}}
 mp = {t: VN["tk", "harvest-c", t, "cotton-p", "self-prop"] for t in HT}
 rows = [({"aw": 1, **{VN["xw", c, w]: -wat[c, w] / U for c, w in CW}}, "=", 0)]
 for c in C:
  cb = {VN["sl", c]: 1, **{VN["xw", c2, w]: -yld[c2, w] for c2, w in CW if c2 == c}, **({mp[t]: p["cotton_loss"] * y0[c] for t in HT} if c == "cotton" else {})}
  xc = {VN["xc", c2, s]: 1 for c2, s in CS if c2 == c}
  rows += [(cb, "=", 0), ({**xc, **{VN["xw", c2, w]: -1 for c2, w in CW if c2 == c}}, "=", 0), (xc, "<=", ag[c])]
 for g, t in sorted(TP):
  tb = {**{VN["xc", c, s]: tr[g, t, c, s] for c, s in CS if (g, t, c, s) in tr}, **{VN["tk", g, t, m, n]: -1 for g2, m, n in tech if g2 == g}}
  if g == "spray" and t in mp: tb[mp[t]] = tb.get(mp[t], 0) + p["extra_spray"]
  rows.append((tb, "=", 0))
 for t in T:
  rows += [({VN["xc", c, s]: lu[c, t, s] for c, s in CS if (c, t, s) in lu}, "<=", L), ({**{VN["xc", c, s]: lreq[c, s, t] for c, s in CS if (c, s, t) in lreq}, **{VN["tk", *q]: tech[q[0], q[2], q[3]] for q in TK if q[1] == t}, VN["em", t]: -p["hrtoday"]}, "<=", 0)]
  for ix, grp in ((2, M), (3, N)):
   for u in grp:
    ec = {VN["tk", *q]: tech[q[0], q[2], q[3]] for q in TK if q[1] == t and q[ix] == u}
    if ec: rows.append(({**ec, VN["eq", u]: -av[u]}, "<=", 0))
 return {"variables": V, "objective": {"sense": "max", "coefficients": obj, "constant": 0}, "constraints": [{"name": f"c{i}", "coefficients": c, "sense": s, "rhs": b} for i, (c, s, b) in enumerate(rows)]}
