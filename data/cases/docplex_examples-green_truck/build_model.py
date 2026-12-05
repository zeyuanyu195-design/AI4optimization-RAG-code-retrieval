def build_model():
    par = {r["parameter"]: int(float(r["value"])) for r in read_csv("data/parameters.csv")}
    hubs = [r["hub"] for r in read_csv("data/hubs.csv")]
    spokes = {r["spoke"]: (float(r["min_dep_time"]), float(r["max_arr_time"])) for r in read_csv("data/spokes.csv")}
    ttypes = {r["truck_type"]: (float(r["capacity"]), float(r["cost_per_mile"]), float(r["miles_per_hour"])) for r in read_csv("data/truck_types.csv")}
    ltimes = {(r["hub"], r["truck_type"]): float(r["load_time"]) for r in read_csv("data/load_times.csv")}
    rrows = read_csv("data/routes.csv")
    srows = read_csv("data/shipments.csv")

    max_trk, max_vol = par["max_trucks"], par["max_volume"]
    Hset = set(hubs)
    T = list(ttypes)
    R = [(r["spoke"], r["hub"]) for r in rrows if r["hub"] in Hset]
    dist = {(r["spoke"], r["hub"]): float(r["distance"]) for r in rrows}
    P = [(s1, h1, s2) for s1, h1 in R for s2, h2 in R if h1 == h2 and s1 != s2]

    e_unld, l_load, poss = {}, {}, {}
    for s, h in R:
        dep, arr = spokes[s]
        d = dist[s, h]
        for t in T:
            lt, mph = ltimes[h, t], ttypes[t][2]
            eu = -int(-(lt + dep + 60.0 * d / mph) // 1)
            ll = int((arr - lt - 60.0 * d / mph) // 1)
            e_unld[s, h, t] = eu
            l_load[s, h, t] = ll
            poss[s, h, t] = 1 if eu < ll else 0

    vn = {(s, h, t): f"trk[{s},{h},{t}]" for s, h in R for t in T}
    vo = {(o, h, d, t): f"out[{o},{h},{d},{t}]" for o, h, d in P for t in T}
    vi = {(o, h, d, t): f"in[{o},{h},{d},{t}]" for o, h, d in P for t in T}

    V = [{"name": vn[k], "type": "integer", "lb": 0, "ub": max_trk} for k in vn]
    V += [{"name": vo[k], "type": "integer", "lb": 0, "ub": max_vol} for k in vo]
    V += [{"name": vi[k], "type": "integer", "lb": 0, "ub": max_vol} for k in vi]

    obj = {vn[s, h, t]: 2.0 * dist[s, h] * ttypes[t][1] for s, h in R for t in T}

    rows = []
    for s, h in R:
        for t in T:
            rows.append(({vn[s, h, t]: 1}, "<=", poss[s, h, t] * max_trk))
    for s, h in R:
        for t in T:
            co = {vi[o, h1, d, t]: 1 for o, h1, d in P if o == s and h1 == h}
            co[vn[s, h, t]] = -ttypes[t][0]
            rows.append((co, "<=", 0))
    for o, h, d in P:
        co = {vi[o, h, d, t]: 1 for t in T}
        co.update({vo[o, h, d, t]: -1 for t in T})
        rows.append((co, "=", 0))
    for sr in srows:
        o, d, vol = sr["origin"], sr["destination"], float(sr["total_volume"])
        co = {vi[o1, h, d1, t]: 1 for o1, h, d1 in P if o1 == o and d1 == d for t in T}
        rows.append((co, "=", vol))
    for s, h in R:
        for t in T:
            co = {}
            thr = l_load[s, h, t]
            for o, h0, s0 in P:
                if h0 == h and s0 == s:
                    for t1 in T:
                        if e_unld[o, h, t1] <= thr:
                            co[vi[o, h, s, t1]] = 1
                    for t2 in T:
                        if l_load[o, h, t2] <= thr:
                            co[vo[o, h, s, t2]] = -1
            rows.append((co, ">=", 0))

    constraints = [{"name": f"c{k}", "coefficients": c, "sense": s, "rhs": b} for k, (c, s, b) in enumerate(rows)]
    return {"variables": V, "objective": {"sense": "min", "coefficients": obj, "constant": 0}, "constraints": constraints}
