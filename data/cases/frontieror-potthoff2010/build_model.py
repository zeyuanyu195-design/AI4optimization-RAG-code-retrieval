def build_model():
    d = read_json("data/instance.json")
    par, dis = d["parameters"], d["disruption"]
    t_res, c_dis = int(dis["rescheduling_time_minutes"]), set(dis.get("canceled_tasks", []))
    tasks = {t["task_id"]: t for t in d["tasks"] if int(t["departure_time_minutes"]) >= t_res and t["task_id"] not in c_dis}
    duties = {u["duty_id"]: u for u in d.get("active_duties", []) + d.get("reserve_duties", [])}
    stns = {s["id"] for s in d["network"]["stations"]}
    taxis = {}
    for tc in d["network"].get("taxi_connections", []):
        u, v, tt = tc["from_station"], tc["to_station"], int(tc["travel_time_minutes"])
        taxis[u, v] = tt
        if tc.get("bidirectional", False):
            taxis[v, u] = tt
    V, obj, rows, cov = [], {}, [], {tid: {} for tid in tasks}
    for did in sorted(duties):
        du = duties[did]
        if du["duty_type"] == "reserve":
            st0, clk0 = du.get("standby_station", du["crew_base"]), max(t_res, int(du["start_time_minutes"]))
        else:
            st0, clk0 = du["crew_base"], int(du["start_time_minutes"])
            for td in du.get("task_details", []):
                dh, dm = td["departure_time"].split(":")
                if int(dh) * 60 + int(dm) >= t_res:
                    break
                ah, am = td["arrival_time"].split(":")
                st0, clk0 = td["arrival_station"], max(clk0, int(ah) * 60 + int(am))
        orig = [tid for tid in du.get("tasks", []) if tid in tasks]
        orig_set, orig_pairs = set(orig), set(zip(orig, orig[1:]))
        rk, lic = set(du.get("route_knowledge", [])), set(du.get("rolling_stock_licenses", []))
        max_end, min_c, base = int(du["end_time_minutes"]) + int(par["max_overtime_minutes"]), int(par["min_connection_time_minutes"]), du["crew_base"]
        cands = [[]] + ([orig] if orig else []) + [[tid] for tid in sorted(tasks)]
        opts, seen = [], {}
        for rt in cands:
            if len(rt) != len(set(rt)):
                continue
            st, clk, tx, rel, ok = st0, clk0, False, False, True
            for pos, tid in enumerate(rt):
                t = tasks.get(tid)
                rs = t.get("rolling_stock_type", "") if t else ""
                if t is None or t["departure_station"] not in rk or t["arrival_station"] not in rk or (rs and rs not in lic):
                    ok = False
                    break
                if t["departure_station"] == st:
                    if int(t["departure_time_minutes"]) < clk + (0 if pos == 0 else min_c):
                        ok = False
                        break
                else:
                    tr = taxis.get((st, t["departure_station"]))
                    if tr is None or clk + tr > int(t["departure_time_minutes"]):
                        ok = False
                        break
                    tx = True
                if int(t["arrival_time_minutes"]) > max_end:
                    ok = False
                    break
                st, clk = t["arrival_station"], int(t["arrival_time_minutes"])
            if not ok:
                continue
            if st != base:
                tr = taxis.get((st, base))
                if tr is not None and clk + tr <= max_end:
                    tx = True
                elif st in stns:
                    rel = True
                else:
                    continue
            key = (tuple(rt), tx, rel)
            if key in seen:
                continue
            seen[key] = 1
            if rt == orig and (not tx) and (not rel):
                cost = 0.0
            else:
                cost = float(
                    int(par["cost_duty_changed"])
                    + int(par["cost_task_reassigned"]) * sum(1 for t in rt if t not in orig_set)
                    + int(par["cost_new_transfer"]) * sum(1 for p in zip(rt, rt[1:]) if p not in orig_pairs)
                    + (int(par["cost_taxi"]) if tx else 0)
                )
            opts.append((rt, cost))
        d_co = {}
        for k, (rt, cost) in enumerate(opts):
            nm = f"x_{did}_{k}"
            V.append({"name": nm, "type": "binary", "lb": 0, "ub": 1})
            if cost:
                obj[nm] = cost
            d_co[nm] = 1
            for tid in rt:
                cov[tid][nm] = 1
        rows.append((d_co, "=", 1))
    for tid, t in tasks.items():
        nm = f"y_{tid}"
        V.append({"name": nm, "type": "binary", "lb": 0, "ub": 1})
        obj[nm] = float(par["cost_cancel_A_to_A"] if t["task_type"] == "A_to_A" else par["cost_cancel_A_to_B"])
        rows.append(({**cov[tid], nm: 1}, ">=", 1))
    return {
        "variables": V,
        "objective": {"sense": "min", "coefficients": obj, "constant": 0},
        "constraints": [{"name": f"c{i}", "coefficients": co, "sense": s, "rhs": b} for i, (co, s, b) in enumerate(rows)],
    }
