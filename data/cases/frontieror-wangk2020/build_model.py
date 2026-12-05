def build_model():
    inst = read_json("data/instance.json")
    rho = {r["parameter"]: float(r["value"]) for r in read_csv("data/parameters.csv")}["rho"]
    T, dl, fls, scs, aps, ce = inst["num_time_periods"], inst["maximum_displacement_delta"], inst["flights"], inst["scenarios"], inst["airports"], inst["capacity_envelopes"]
    S, flt = range(len(scs)), {f["id"]: f for f in fls}
    F = list(flt)
    ac = inst["aircraft_connections"]
    E2 = [(c["flight_i"], c["flight_j"], c["min_connection_time"]) for c in ac]
    e1 = {}
    for c in ac + inst["passenger_connections"]:
        ij = (c["flight_i"], c["flight_j"])
        e1[ij] = max(e1.get(ij, 0), c["min_connection_time"])
    Fd, Fa = {k: [] for k in aps}, {k: [] for k in aps}
    Bd, Ba, Td, Ta, ld, la0, la = {}, {}, {}, {}, {}, {}, {}
    for f in fls:
        i, sd, sa, dm = f["id"], f["dep_period"], f["arr_period"], f["delta_min"]
        Fd[f["dep_airport"]].append(i)
        Fa[f["arr_airport"]].append(i)
        ld[i], la0[i], la[i] = sd - dl, sa - dl, sd - dl + dm
        Bd[i], Ba[i] = range(ld[i] + 1, sd + dl + 1), range(la0[i] + 1, sa + dl + 1)
        Td[i], Ta[i] = range(ld[i] + 1, sd + dl + f["max_dep_delay"] + 1), range(la[i] + 1, sa + dl + f["max_arr_delay"] + 1)
    bk = [("w", i, t) for i in F for t in Bd[i]] + [("a", i, t) for i in F for t in Ba[i]]
    bk += [("x", i, t, s) for s in S for i in F for t in Td[i]] + [("y", i, t, s) for s in S for i in F for t in Ta[i]]
    ck = [(g, i, s) for s in S for i in F for g in ("d", "r")]
    N = {k: str(k) for k in bk + ck}
    V = [{"name": N[k], "type": "binary", "lb": 0, "ub": 1} for k in bk] + [{"name": N[k], "type": "continuous", "lb": 0, "ub": None} for k in ck]
    obj, c0 = {}, 0.0
    for i in F:
        sd = flt[i]["dep_period"]
        for t in Bd[i]:
            w = rho * abs(t - sd)
            if t - 1 <= ld[i]:
                c0 += w
            elif ("w", i, t - 1) in N:
                obj[N["w", i, t - 1]] = obj.get(N["w", i, t - 1], 0) + w
            obj[N["w", i, t]] = obj.get(N["w", i, t], 0) - w
    for s in S:
        ps = (1 - rho) * scs[s]["probability"]
        obj.update({**{N["d", i, s]: ps * flt[i]["cost_dep_delay"] for i in F}, **{N["r", i, s]: ps * flt[i]["cost_arr_delay"] for i in F}})
    rows = []
    for g, W, lo in (("w", Bd, ld), ("a", Ba, la0)):
        for i in F:
            for t in W[i]:
                rows.append(({N[g, i, t]: 1, N[g, i, t - 1]: -1}, "<=", 0) if (g, i, t - 1) in N else ({N[g, i, t]: 1}, "<=", int(t - 1 <= lo[i])))
    for i in F:
        rows.append(({**{N["a", i, t]: 1 for t in Ba[i]}, **{N["w", i, t]: -1 for t in Bd[i]}}, "=", flt[i]["delta_sch"] - la0[i] + ld[i]))
    for (fi, fj), tau in e1.items():
        rows.append(({**{N["w", fj, t]: 1 for t in Bd[fj]}, **{N["a", fi, t]: -1 for t in Ba[fi]}}, ">=", tau - ld[fj] + la0[fi]))
    for s in S:
        for g, W, lo in (("x", Td, ld), ("y", Ta, la)):
            for i in F:
                for t in W[i]:
                    rows.append(({N[g, i, t, s]: 1, N[g, i, t - 1, s]: -1}, "<=", 0) if (g, i, t - 1, s) in N else ({N[g, i, t, s]: 1}, "<=", int(t - 1 <= lo[i])))
        for i in F:
            f = flt[i]
            rows.append(({**{N["x", i, t, s]: 1 for t in Td[i]}, **{N["w", i, t]: -1 for t in Bd[i]}, N["d", i, s]: -1}, "=", 0))
            rows.append(({**{N["y", i, t, s]: 1 for t in Ta[i]}, **{N["a", i, t]: -1 for t in Ba[i]}, N["r", i, s]: -1}, "<=", la0[i] - la[i]))
            rows.append(({N["d", i, s]: 1}, "<=", f["max_dep_delay"]))
            rows.append(({N["r", i, s]: 1}, "<=", f["max_arr_delay"]))
            co = {**{N["y", i, t, s]: 1 for t in Ta[i]}, **{N["x", i, t, s]: -1 for t in Td[i]}}
            rows.append((co, ">=", f["delta_min"] - la[i] + ld[i]))
            rows.append((co.copy(), "<=", f["delta_max"] - la[i] + ld[i]))
            for t in Bd[i]:
                if ("x", i, t, s) in N:
                    rows.append(({N["x", i, t, s]: 1, N["w", i, t]: -1}, ">=", 0))
            sh = f["delta_sch"] - f["delta_min"]
            for t in Ba[i]:
                if ("y", i, t - sh, s) in N:
                    rows.append(({N["y", i, t - sh, s]: 1, N["a", i, t]: -1}, ">=", 0))
        for fi, fj, tau in E2:
            rows.append(({**{N["x", fj, t, s]: 1 for t in Td[fj]}, **{N["y", fi, t, s]: -1 for t in Ta[fi]}}, ">=", tau - ld[fj] + la[fi]))
        for k in aps:
            oc = scs[s]["operating_conditions"][k]
            for t in range(1, T + 1):
                for sg in ce[k][oc[t - 1]]:
                    co, cs = {}, 0
                    for w, g, fk, lo in ((sg["a"], "x", Fd[k], ld), (sg["b"], "y", Fa[k], la)):
                        if w:
                            for i in fk:
                                for tt, v in ((t - 1, w), (t, -w)):
                                    if tt <= lo[i]:
                                        cs += v
                                    elif (g, i, tt, s) in N:
                                        co[N[g, i, tt, s]] = co.get(N[g, i, tt, s], 0) + v
                    rows.append((co, "<=", sg["Q"] - cs))
    return {"variables": V, "objective": {"sense": "min", "coefficients": obj, "constant": c0}, "constraints": [{"name": f"c{i}", "coefficients": c, "sense": s, "rhs": b} for i, (c, s, b) in enumerate(rows)]}
