def build_model():
 st, cm0, io0, uu0, cp0, ds0, rd0, pa = [read_csv_rows(f"data/{f}.csv")[1:] for f in ("sites", "commodities", "io_coeffs", "unit_use", "capacities", "distances", "regional_demand", "parameters")]
 p = {k: float(v) for k, v in pa}
 sh, rf, rk, ff, fk = p["sh"], p["rf"], p["rk"], p["ff"], p["fk"]
 tr, mult, own, osh, fl, res, sd = {}, {}, {}, {}, {}, {}, {}
 for s, t, ut, rm, o, sh0, fg, rc, gk, pk in st:
  tr[s], mult[s], own[s], fl[s], res[s], sd[s] = t, float(ut) * float(rm), o, fg.split(), rc, min(float(gk), float(pk))
  if o: osh[o] = float(sh0)
 IM, IR, IS, J = [[s for s in tr if tr[s] == k] for k in ("mine", "raw", "mill", "market")]
 F, RS = IM + IR + IS, IR + IS
 CS, gp, ls, dp, ip, rsh, ad = [], {}, {}, {}, {}, {}, {}
 for c, g, *v in cm0:
  CS.append(c); gp[c] = g.split(); ls[c], dp[c], ip[c], rsh[c], dm, sm = [float(x) for x in v]; ad[c] = dm - sm
 CT = {"mine": [c for c in CS if "cm" in gp[c]], "raw": [c for c in CS if "cr" in gp[c]], "mill": CS}
 CF = [c for c in CS if "cf" in gp[c]]
 io, bu, mc = {(w, c, q): float(v) for w, c, q, v in io0}, {(u, q): float(v) for u, q, v, _ in uu0}, {q: float(k) for _, q, _, k in uu0 if float(k)}
 cap = {(u, s): float(v) * mult[s] for u, s, v in cp0}
 ppos, posp, posn = {}, {}, {}
 for s in F:
  t = tr[s]; w = s if t == "mill" else t
  for q in {q2: 1 for w2, _, q2 in io if w2 == w}:
   ok = io.get((w, res[s], q), 0) != 0 if t == "mine" else any(io.get((w, c, q), 0) for c in CT[t])
   if ok and all((u, s) in cap for (u, q2), b in bu.items() if q2 == q and b):
    ppos[q, s] = 1
    for c in CT[t]:
     av = io.get((w, c, q), 0)
     if av: (posp if av > 0 else posn)[c, s] = 1
 xmp = {(c, m, d): 1 for m in IM if "imres" not in fl[m] for c in CT["mine"] for d in IS}
 rd = {}
 for a, b, k, lc in ds0:
  rd[a, b] = float(k)
  if a in IS and b in IS: rd[b, a] = float(k)
  if lc:
   for c2 in (CT["mine"] if lc == "*" else [lc]): xmp[c2, a, b] = 1
 tc = {(u, v): (ff + fk * k) if v in J else (rf + rk * k) for (u, v), k in rd.items() if k}
 pf, rg = {s: ff + fk * d for s, d in sd.items() if d}, {(c, j): float(v) for c, j, v in rd0}
 EX = [(c, s) for c, s in posp if s in IS and c in CF]
 X = [(c, m, d) for c, m, d in xmp if (c, m) in posp and (c, d) in posn and ("cmr" if d in IR else "cms") in gp[c]]
 X += [(c, u, v) for c, u in posp if u in RS and ("crs" if u in IR else "css") in gp[c] for v in IS if (c, v) in posn] + [(c, s, j) for c, s in EX for j in J]
 VI = [(c, s) for c, s in posn if s in IS and "crv" in gp[c]] + [(c, j) for c in CF for j in J]
 sp = [((0, q, s), None, mc.get(q, 0) if s in IM else 0) for q, s in ppos] + [((1, c, u, v), None, tc.get((u, v), 0)) for c, u, v in X]
 sp += [((2, c, s), 0 if "u0" in gp[c] else None, dp[c]) for c, s in posn if s in RS and "craw" in gp[c]]
 sp += [((3, c, d), 0 if "v0" in gp[c] else None, (rf + rk * sd[d] if d in IS and sd[d] else pf.get(d, 0)) + sh * ip[c]) for c, d in VI]
 sp += [((4, c, s), None, pf.get(s, 0) - sh * p["efac"] * ip[c]) for c, s in EX]
 N = {k: str(k) for k, _, _ in sp}
 rows = [({N[0, q, s]: b for (u2, q), b in bu.items() if u2 == u and (q, s) in ppos}, "<=", kv) for (u, s), kv in cap.items()]
 for s in F:
  w0 = s if s in IS else tr[s]
  for c in CT[tr[s]]:
   mb = {N[0, q, s]: io[w0, c, q] for q, s2 in ppos if s2 == s and io.get((w0, c, q))}
   for c2, u, v in X:
    if c2 == c and (u == s or v == s):
     w = (ls[c] if v == s else 0) - (u == s)
     if w: mb[N[1, c, u, v]] = w
   for k, v in ((2, 1), (3, 1), (4, -1)):
    if (k, c, s) in N: mb[N[k, c, s]] = v
   if mb: rows.append((mb, ">=", 0))
 for c in CF:
  rc, a0 = ("rebars", rsh[c] * ad["rebars"]) if rsh[c] else (c, ad[c])
  rows += [({**{N[1, c, s, j]: 1 for c2, s in EX if c2 == c}, N[3, c, j]: 1}, ">=", a0 * rg.get((rc, j), 0) / p["pscale"]) for j in J] + [({N[4, c2, s]: 1 for c2, s in EX if c2 == c}, "<=", p["emax"])]
 ps_p, PK = [s for s in IS if ("pellets", s) in posn], "pellets"
 rows += [({N[4, c, s]: 1 for c, s in EX}, "<=", p["etot"])] + [({N[1, PK, "penacol", s]: 1 for s in ps_p if own[s] == o}, "<=", sh0 * cap["pellet", "penacol"]) for o, sh0 in osh.items()] + [({N[1, PK, "alzada", s]: 1 for s in ps_p if "isex" in fl[s]}, "=", 0)]
 return {"variables": [{"name": N[k], "type": "continuous", "lb": 0, "ub": hi} for k, hi, _ in sp], "objective": {"sense": "min", "coefficients": {N[k]: v / p["scale"] for k, _, v in sp if v}, "constant": 0}, "constraints": [{"name": f"c{i}", "coefficients": c, "sense": s, "rhs": b} for i, (c, s, b) in enumerate(rows)]}
