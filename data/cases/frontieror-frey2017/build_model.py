def build_model():
    inst = read_json("data/instance.json")
    T = inst["planning_horizon"]["num_periods"]
    ob, cs = inst["objective"], inst["central_storage"]
    uta, uvs, pns = ob["target_utilization"], ob["threshold_values"], ob["penalties"]
    Ks, dr, dof, wr = cs["capacity_bags"], cs["depletion_rate_bags_per_period"], cs["depletion_offset_periods"], inst["working_rate_bags_per_period"]
    cars, cts, pks, fls = inst["carousels"], inst["carousel_types"], inst["peak_intervals"], inst["flights"]
    K, M, F, C = range(len(uvs)), range(len(pks)), range(len(fls)), range(len(cars))
    Cr = {}
    for c, car in enumerate(cars):
        rt = str(car["type_r"])
        Cr[rt] = Cr.get(rt, []) + [c]
    R = sorted(Cr.keys())
    tus, TI, wrg, phi, gam, act = {}, {}, {}, {}, {}, {}
    for i, f in enumerate(fls):
        pr, es0, ls, se = f["arrival_profile"], f["earliest_start_period"], f["latest_start_period"], f["end_period"]
        cm, es = 0, es0
        for j, a in enumerate(pr):
            cm += a
            if cm > 0:
                es = max(es0, min(es0 + j, ls))
                break
        for t in range(es, se):
            act[t] = act.get(t, []) + [i]
        tus[i] = [(sh, sd) for sh in range(es, ls + 1) for sd in range(sh, se - dof)]
        TI[i] = range(len(tus[i]))
        ws, wb = set(), f["working_station_bounds_by_carousel_type"]
        for rt in R:
            if rt in wb:
                wrg[i, rt] = range(wb[rt]["Wmin"], wb[rt]["Wmax"] + 1)
                ws.update(wrg[i, rt])
        for ti, (sh, sd) in enumerate(tus[i]):
            sb, pd = 0, {}
            for t in range(es, T):
                ix = t - es
                if 0 <= ix < len(pr) and t < sh:
                    sb += pr[ix]
                if t >= sd and sb > 0:
                    sb -= min(sb, dr)
                if sb > 0:
                    pd[t] = sb
                elif t > sd:
                    break
            phi[i, ti] = pd
            sb0 = sum(pr[j] for j in range(len(pr)) if es + j < sh)
            for w in ws:
                sb, bb, gd = sb0, 0, {}
                for t in range(sh, se):
                    ix = t - es
                    if 0 <= ix < len(pr):
                        bb += pr[ix]
                    if t >= sd and sb > 0:
                        dp = min(sb, dr)
                        bb += dp
                        sb -= dp
                    bb -= min(bb, w * wr)
                    if bb > 0:
                        gd[t] = bb
                gam[i, w, ti] = gd
    cw_i = {i: [(c, w) for c in C if (i, str(cars[c]["type_r"])) in wrg for w in wrg[i, str(cars[c]["type_r"])]] for i in F}
    xk = [("x", i, c, w, ti) for i in F for c, w in cw_i[i] for ti in TI[i]]
    yk = [("y", c, k, m) for c in C for k in K for m in M]
    zk = [("z", i, ti) for i in F for ti in TI[i]]
    N = {k: str(k) for k in xk + yk + zk}
    V = [{"name": N[k], "type": "binary", "lb": 0, "ub": 1} for k in xk + yk] + [{"name": N[k], "type": "continuous", "lb": 0, "ub": 1} for k in zk]
    obj = {N["y", c, k, m]: pns[k] for c in C for k in K for m in M}
    rows = []
    for i in F:
        rows.append(({N["x", i, c, w, ti]: 1 for c, w in cw_i[i] for ti in TI[i]}, "=", 1))
        for ti in TI[i]:
            rows.append(({**{N["x", i, c, w, ti]: 1 for c, w in cw_i[i]}, N["z", i, ti]: -1}, "=", 0))
    for rt in R:
        kws, kpp, icb = cts[rt]["Kws"], cts[rt]["Kpp"], 1.0 / cts[rt]["Kcb"]
        for t in range(T):
            tm = [(i, w, ti) for i in act.get(t, []) if (i, rt) in wrg for w in wrg[i, rt] for ti, (sh, _) in enumerate(tus[i]) if sh <= t]
            if tm:
                for c in Cr[rt]:
                    rows.append(({N["x", i, c, w, ti]: w for i, w, ti in tm}, "<=", kws))
                    rows.append(({N["x", i, c, w, ti]: fls[i]["num_containers"] for i, w, ti in tm}, "<=", kpp))
        for m, pk in enumerate(pks):
            for t in range(pk["start_period"], pk["end_period"] + 1):
                tm = [(i, w, ti, gam[i, w, ti][t] * icb) for i in act.get(t, []) if (i, rt) in wrg for w in wrg[i, rt] for ti in TI[i] if t in gam[i, w, ti]]
                for c in Cr[rt]:
                    rows.append(({**{N["x", i, c, w, ti]: cf for i, w, ti, cf in tm}, **{N["y", c, k, m]: -uvs[k] for k in K}}, "<=", uta))
    for t in range(T):
        co = {N["z", i, ti]: phi[i, ti][t] for i in F for ti in TI[i] if t in phi[i, ti]}
        if co:
            rows.append((co, "<=", Ks))
    for c in C:
        for m in M:
            rows.append(({N["y", c, k, m]: 1 for k in K}, "<=", 1))
    return {"variables": V, "objective": {"sense": "min", "coefficients": obj, "constant": 0}, "constraints": [{"name": f"c{k}", "coefficients": c, "sense": s, "rhs": r} for k, (c, s, r) in enumerate(rows)]}
