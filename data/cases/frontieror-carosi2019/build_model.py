def build_model():
    raw = read_json("data/instance.json")
    par = {r["parameter"]: float(r["value"]) for r in read_csv("data/parameters.csv")}
    M, wbuf, sm = raw.get("M", par["vehicle_cost_M"]), par["outline_wait_buffer_minutes"], par["minutes_per_hour"]
    mf = raw.get("max_fleet")
    cap_K = mf if (mf is not None and mf > 0) else par["default_max_fleet"]
    alpha = raw.get("objective_function", {}).get("alpha", 1.0)
    dirs = [d["pattern_id"] for d in raw["directions"]]
    st_lk = {(tm, e["time_window_index"]): (e["min_stopping_time_minutes"], e["max_stopping_time_minutes"]) for tm, es in raw["stopping_times"].items() for e in es}
    pl_lk = {(tm, e["time_window_index"]): (e["pull_out_time_minutes"], e["pull_in_time_minutes"]) for tm, es in raw["pull_in_out_times"].items() for e in es}
    dp_lk = {e["time_window_index"]: e["min_stopping_time_minutes"] for e in raw["stopping_times"].get("O", [])}
    hw_lk = {w["index"]: (w["ideal_headway_seconds"] / sm, w["min_headway_seconds"] / sm, w["max_headway_seconds"] / sm) for w in raw["time_windows"]}
    trips, itw, ftw = raw["potential_trips"], raw.get("initial_trip_time_windows", {}), raw.get("final_trip_time_windows", {})
    V, obj, rows, bs = [], {}, [], {t["id"]: [] for t in trips}
    for d in dirs:
        td = [t for t in trips if t["pattern_id"] == d]
        ini = {t["id"] for t in td if t["time_window_index"] == itw[d]} if d in itw else {t["id"] for t in td}
        fin = {t["id"] for t in td if t["time_window_index"] == ftw[d]} if d in ftw else {t["id"] for t in td}
        src, snk = ("s", d), ("t", d)
        ad = {(src, t["id"]): 0 for t in td if t["id"] in ini}
        std = [t for _, _, t in sorted((t["main_stop_arrival_time_minutes"], p, t) for p, t in enumerate(td))]
        for ii, ti in enumerate(std):
            lh, lmn, lmx = hw_lk[ti["time_window_index"]]
            ai, i = ti["main_stop_arrival_time_minutes"], ti["id"]
            for jj in range(ii + 1, len(std)):
                hw = std[jj]["main_stop_arrival_time_minutes"] - ai
                if hw > lmx:
                    break
                if hw >= lmn:
                    ad[i, std[jj]["id"]] = (hw - lh) ** 2
        ad.update({(t["id"], snk): 0 for t in td if t["id"] in fin})
        nd = [src, snk] + [t["id"] for t in td]
        inc = {n: {} for n in nd}
        for (u, v), cst in ad.items():
            nm = str(("y", d, u, v))
            V.append({"name": nm, "type": "binary", "lb": 0, "ub": 1})
            if cst:
                obj[nm] = cst
            inc[v][nm], inc[u][nm] = 1, -1
            if v in bs:
                bs[v].append(nm)
        for n in nd:
            rows.append((inc[n], "=", -1 if n == src else (1 if n == snk else 0)))
    om, op, va = "O-", "O+", {}
    for t in trips:
        i, tw = t["id"], t["time_window_index"]
        va[(i, 0), (i, 1)] = (0, 1)
        va[om, (i, 0)] = (pl_lk.get((t["start_terminal"], tw), (0, 0))[0], 1)
        va[(i, 1), op] = (pl_lk.get((t["end_terminal"], tw), (0, 0))[1], 1)
    sst = [t for _, _, t in sorted((t["departure_time_minutes"], p, t) for p, t in enumerate(trips))]
    for ii, ti in enumerate(sst):
        i, twi, eni, eti = ti["id"], ti["time_window_index"], ti["end_terminal"], ti["arrival_time_minutes"]
        mnd, mxd = st_lk.get((eni, twi), (0, 9999))
        pii, ddi = pl_lk.get((eni, twi), (0, 0))[1], dp_lk.get(twi, 0)
        mxw = max(mxd, pii + ddi + wbuf)
        for jj in range(ii + 1, len(sst)):
            tj = sst[jj]
            wt = tj["departure_time_minutes"] - eti
            if wt < 0:
                continue
            if wt > mxw:
                break
            j, snj = tj["id"], tj["start_terminal"]
            poj = pl_lk.get((snj, tj["time_window_index"]), (0, 0))[0]
            if eni == snj:
                if mnd <= wt <= mxd:
                    va[(i, 1), (j, 0)] = (wt - mnd, 1)
            elif wt >= pii + ddi + poj:
                va[(i, 1), (j, 0)] = (pii + poj, 1)
    va[op, om] = (M, cap_K)
    vn = [om, op] + [(t["id"], s) for t in trips for s in (0, 1)]
    vinc = {n: {} for n in vn}
    for (u, v), (cst, cap) in va.items():
        nm = str(("x", u, v))
        V.append({"name": nm, "type": "continuous", "lb": 0, "ub": cap})
        if alpha * cst:
            obj[nm] = alpha * cst
        vinc[v][nm], vinc[u][nm] = 1, -1
    for n in vn:
        rows.append((vinc[n], "=", 0))
    for t in trips:
        i = t["id"]
        rows.append(({**{nm: 1 for nm in bs[i]}, str(("x", (i, 0), (i, 1))): -1}, "=", 0))
    return {"variables": V, "objective": {"sense": "min", "coefficients": obj, "constant": 0}, "constraints": [{"name": f"c{k}", "coefficients": c, "sense": s, "rhs": r} for k, (c, s, r) in enumerate(rows)]}
