def build_model():
    dat = read_json("data/instance.json")
    dep, custs = dat["depot"], dat["customers"]
    nd, nv, Q, D = int(dat["num_days"]), int(dat["num_vehicles"]), float(dat["vehicle_capacity"]), float(dat["max_route_duration"])
    did, ad, bd = int(dep["id"]), float(dep["time_window"][0]), float(dep["time_window"][1])
    locs = [dep] + custs
    dist, tt = {}, {}
    for u in locs:
        uid, ux, uy, us = int(u["id"]), float(u["x"]), float(u["y"]), float(u["service_time"])
        for v in locs:
            vid = int(v["id"])
            dv = ((ux - float(v["x"])) ** 2 + (uy - float(v["y"])) ** 2) ** 0.5
            dist[uid, vid], tt[uid, vid] = dv, dv + us
    all_routes = {}
    for p in range(nd):
        vis = []
        for cu in custs:
            cid, tw0, tw1 = int(cu["id"]), float(cu["time_window"][0]), float(cu["time_window"][1])
            seen, uq = set(), []
            for sc in cu["schedules"]:
                for pt in sc["parts"]:
                    if int(pt["visit_day"]) == p and int(pt["days_covered"]) not in seen:
                        seen_l = int(pt["days_covered"])
                        seen.update([seen_l])
                        uq.append((seen_l, float(pt["demand_per_visit"])))
            if uq:
                vis.append((cid, tw0, tw1, uq))
        rts, front = [], [(did, (), 0.0, ad, 0.0, -bd, 0.0, ())]
        for _ in range(len(vis)):
            nxt = []
            for prev, used, dem, et, ed, eh, c0, pts in front:
                for cid, tw0, tw1, uq in vis:
                    if cid not in used:
                        tij = tt[prev, cid]
                        et2 = max(tw0, et + tij)
                        ed2 = max(ed + tij, eh + tw0)
                        eh2 = max(ed + tij - tw1, eh)
                        if et2 <= tw1 and ed2 <= D:
                            c2, tb = c0 + dist[prev, cid], tt[cid, did]
                            ok_ret = et2 + tb <= bd and max(ed2 + tb, eh2 + ad) <= D
                            for l, dpv in uq:
                                if dem + dpv <= Q:
                                    npts = pts + ((cid, l),)
                                    if ok_ret:
                                        rts.append((c2 + dist[cid, did], dict(npts)))
                                    nxt.append((cid, used + (cid,), dem + dpv, et2, ed2, eh2, c2, npts))
            front = nxt
        all_routes[p] = rts
    lam = {(p, r): f"lam_{p}_{r}" for p in range(nd) for r in range(len(all_routes[p]))}
    z = {(int(cu["id"]), s): f"z_{int(cu['id'])}_{s}" for cu in custs for s in range(len(cu["schedules"]))}
    vars_list = [{"name": nm, "type": "binary", "lb": 0, "ub": 1} for nm in (*lam.values(), *z.values())]
    obj = {lam[p, r]: all_routes[p][r][0] for p in range(nd) for r in range(len(all_routes[p])) if all_routes[p][r][0]}
    rows = []
    for cu in custs:
        cid, scs = int(cu["id"]), cu["schedules"]
        rows.append(({z[cid, s]: 1 for s in range(len(scs))}, "=", 1))
        for p in range(nd):
            ls = sorted({int(pt["days_covered"]) for sc in scs for pt in sc["parts"] if int(pt["visit_day"]) == p})
            for l in ls:
                co = {lam[p, r]: 1 for r, (_, mp) in enumerate(all_routes[p]) if mp.get(cid) == l}
                for s, sc in enumerate(scs):
                    if any(int(pt["visit_day"]) == p and int(pt["days_covered"]) == l for pt in sc["parts"]):
                        co[z[cid, s]] = -1
                if co:
                    rows.append((co, "=", 0))
    for p in range(nd):
        rows.append(({lam[p, r]: 1 for r in range(len(all_routes[p]))}, "<=", nv))
    return {
        "variables": vars_list,
        "objective": {"sense": "min", "coefficients": obj, "constant": 0},
        "constraints": [{"name": f"c{k}", "coefficients": co, "sense": s, "rhs": b} for k, (co, s, b) in enumerate(rows)],
    }
