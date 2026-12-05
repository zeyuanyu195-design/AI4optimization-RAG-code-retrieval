def build_model():
    kv = {r["parameter"].strip(): r["value"].strip() for r in read_csv("data/problem_structure.csv")}
    n, m, nt = int(kv["N"]), int(kv["M"]), int(kv["num_time_vars"])
    base = float(kv["baseline_assignment_cost"])
    big_m = float(kv["pair_time_link_big_m"])
    smap = {"G": ">=", "L": "<=", "E": "="}
    ps = smap[kv["pair_time_link_default_sense"]]
    cs = smap[kv["chassis_time_default_sense"]]
    crhs = float(kv["chassis_time_default_rhs"])

    tb = {int(r["time_id"]): (float(r["lower_bound"]), float(r["upper_bound"])) for r in read_csv("data/time_bounds.csv")}
    tids = sorted(tb) if tb else list(range(nt))
    grp = sorted({int(r["order_id"]) for r in read_csv("data/order_groups.csv")})
    ec = {(int(r["order_id"]), int(r["chassis_id"])): float(r["cost"]) for r in read_csv("data/assignment_costs.csv")}

    O, C = list(range(n)), list(range(m))
    x = {(o, c): f"x[{o},{c}]" for o in O for c in C}
    t = {k: f"t[{k}]" for k in tids}

    variables = (
        [{"name": x[o, c], "type": "binary", "lb": 0, "ub": 1} for o in O for c in C]
        + [{"name": t[k], "type": "continuous", "lb": tb[k][0] if k in tb else None, "ub": tb[k][1] if k in tb else None} for k in tids]
    )

    obj = {x[o, c]: cost - base for (o, c), cost in ec.items() if cost != base}
    rows = []
    for o in O:
        rows.append(({x[o, c]: 1.0 for c in C}, "=", 1.0))
    for c in C:
        rows.append(({x[o, c]: 1.0 for o in O}, "=", 1.0))
    for r in read_csv("data/pair_time_link_rules.csv"):
        rhs, oid, alt = float(r["rhs"]), int(r["order_id"]), int(r["chassis_alternative"])
        tfr, tto, fc = int(r["time_from"]), int(r["time_to"]), float(r["fixed_choice_coefficient"])
        co = {}
        co[t[tto]] = co.get(t[tto], 0.0) + 1.0
        co[t[tfr]] = co.get(t[tfr], 0.0) - 1.0
        co[x[oid, oid]] = co.get(x[oid, oid], 0.0) + fc
        co[x[oid, alt]] = co.get(x[oid, alt], 0.0) - big_m
        rows.append((co, ps, rhs))
    for r in read_csv("data/chassis_time_rules.csv"):
        cid, tid, cf = int(r["chassis_id"]), int(r["time_id"]), float(r["assignment_coefficient"])
        co = {t[tid]: 1.0}
        for o in grp:
            co[x[o, cid]] = co.get(x[o, cid], 0.0) + cf
        rows.append((co, cs, crhs))

    return {
        "variables": variables,
        "objective": {"sense": "min", "coefficients": obj, "constant": base * n},
        "constraints": [{"name": f"c{i}", "coefficients": c, "sense": s, "rhs": b} for i, (c, s, b) in enumerate(rows)],
    }
