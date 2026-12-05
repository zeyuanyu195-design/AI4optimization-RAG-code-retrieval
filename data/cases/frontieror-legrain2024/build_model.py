def build_model():
    inst = read_json("data/instance.json")
    nD, s0 = int(inst["instance_metadata"]["num_days"]), "None"
    Sw, Sk, nurses = inst["shifts"], inst["skills"], inst["nurses"]
    W = [(wk["week"], [wk[k] for k in ("friday", "saturday", "sunday") if k in wk]) for wk in inst["weekends"]]
    dem, cz = inst["demand"], float(inst["unsatisfied_demand_penalty"])
    hard, sf = inst["constraints"]["hard_constraints"], inst["constraints"]["soft_constraints"]
    S, D = Sw + [s0], list(range(1, nD + 1))
    nsk, I, h_sk = {n["id"]: set(n["skills"]) for n in nurses}, [n["id"] for n in nurses], hard.get("skill_requirement", True)
    w = {(i, d, s): str((0, i, d, s)) for i in I for d in D for s in S}
    y = {(i, d, s, g): str((1, i, d, s, g)) for i in I for d in D for s in Sw for g in Sk if (not h_sk) or g in nsk[i]}
    z = {(d, s, g): str((2, d, s, g)) for d in D for s in Sw for g in Sk}
    sp = [(v, 1, 0) for v in (*w.values(), *y.values())] + [(v, 0, cz) for v in z.values()]
    rows, sr, u = [], [], {}
    for i in I:
        for d in D:
            rows.append(({w[i, d, s]: 1 for s in S}, "=", 1))
            for s in Sw:
                rows.append(({**{y[i, d, s, g]: -1 for g in Sk if (i, d, s, g) in y}, w[i, d, s]: 1}, "=", 0))
    for fp in hard.get("forbidden_patterns", []):
        pat = fp["pattern"]
        L = len(pat)
        if L >= 2 and all(sh in S for _, sh in pat):
            rows.extend([({w[i, d + k, sh]: 1 for k, (_, sh) in enumerate(pat)}, "<=", L - 1) for i in I for d in D[: nD - L + 1]])
    for d in D:
        for s, dm in dem.get(f"day_{d}", {}).items():
            for g in Sk:
                if s in Sw and g in dm:
                    rows.append(({**{y[i, d, s, g]: 1 for i in I if (i, d, s, g) in y}, z[d, s, g]: 1}, ">=", float(dm[g])))
    tw, tww, cww = sf.get("total_working_days"), sf.get("total_worked_weekends"), sf.get("consecutive_worked_weekends")
    if tw:
        for i in I:
            sr.extend([({w[i, d, s0]: 1 for d in D}, ">=", nD - tw["max"], tw["penalty_over"]), ({w[i, d, s0]: -1 for d in D}, ">=", tw["min"] - nD, tw["penalty_under"])])
    if tww or cww:
        for i in I:
            for ki, wds in W:
                nm = str((3, i, ki))
                u[i, ki] = nm
                sp.append((nm, 1, 0))
                rows.extend([({nm: 1, w[i, wd, s]: -1}, ">=", 0) for wd in wds for s in Sw] + [({**{w[i, wd, s]: -1 for wd in wds for s in Sw}, nm: 1}, "<=", 0)])
    if tww:
        sr.extend([({u[i, ki]: -1 for ki, _ in W}, ">=", -tww["max"], tww["penalty"]) for i in I])
    for r, sg in ((sf.get("consecutive_working_days"), 1), (sf.get("consecutive_days_off"), -1)):
        if r:
            mn, mx, po, pu = int(r["min"]), int(r["max"]), r["penalty_over"], r["penalty_under"]
            for i in I:
                sr.extend([({w[i, d + k, s0]: -sg for k in range(mx + 1)}, "<=", -1 if sg == 1 else mx, po) for d in D[: nD - mx]])
                for g in range(1, mn):
                    sr.extend([({**{w[i, d + k, s0]: sg for k in range(g)}, w[i, d - 1, s0]: -sg, w[i, d + g, s0]: -sg}, ">=", -1 if sg == 1 else 1 - g, pu) for d in D[1 : nD - g]])
    css = sf.get("consecutive_same_shift")
    if css:
        mx = int(css["max"])
        sr.extend([({w[i, d + k, s]: 1 for k in range(mx + 1)}, "<=", mx, css["penalty"]) for i in I for s in Sw for d in D[: nD - mx]])
    if cww and u:
        mx = int(cww["max"])
        sr.extend([({u[i, W[st + k][0]]: 1 for k in range(mx + 1)}, "<=", mx, cww["penalty"]) for i in I for st in range(max(0, len(W) - mx))])
    iw = sf.get("identical_weekend")
    if iw and iw.get("enabled", False):
        for i in I:
            for ki, wds in W:
                if len(wds) >= 2:
                    nm, bd = str((4, i, ki)), wds[0]
                    sp.append((nm, 1, float(iw["penalty"])))
                    for od in wds[1:]:
                        for s in S:
                            rows.extend([({nm: 1, w[i, bd, s]: -1, w[i, od, s]: 1}, ">=", 0), ({nm: 1, w[i, od, s]: -1, w[i, bd, s]: 1}, ">=", 0)])
    for n in nurses:
        i = n["id"]
        for pf in n.get("preferences", []):
            d, mp = int(pf["day"]), {"day_off": (s0, 1, 1), "day_on": (s0, -1, 0), "shift_on": (pf["shift"], 1, 1), "shift_off": (pf["shift"], -1, 0)}.get(pf["type"])
            if 1 <= d <= nD and mp and mp[0] in S:
                sr.append(({w[i, d, mp[0]]: mp[1]}, ">=", mp[2], pf["penalty"]))
    for co, s, b, pen in sr:
        nm = str(len(sp))
        sp.append((nm, 0, float(pen)))
        rows.append(({**co, nm: -1 if s == "<=" else 1}, s, float(b)))
    V = [{"name": k, "type": "binary" if b else "continuous", "lb": 0, "ub": 1 if b else None} for k, b, _ in sp]
    return {"variables": V, "objective": {"sense": "min", "coefficients": {k: c for k, _, c in sp if c}, "constant": 0}, "constraints": [{"name": f"c{k}", "coefficients": c, "sense": s, "rhs": b} for k, (c, s, b) in enumerate(rows)]}
