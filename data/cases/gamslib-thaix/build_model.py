def build_model():
    ports = read_csv("data/ports.csv")
    classes = read_csv("data/ship_classes.csv")
    voyages_rows = read_csv("data/voyages.csv")
    kp_set = set((r["ship_class"], r["port"]) for r in read_csv("data/port_capability.csv"))
    vp_rows = read_csv("data/voyage_ports.csv")
    par = {r["parameter"]: float(r["value"]) for r in read_csv("data/parameters.csv")}

    P = [r["port"] for r in ports]
    K = [r["ship_class"] for r in classes]
    V = [r["voyage"] for r in voyages_rows]
    d = {r["port"]: float(r["men_needing_transport"]) for r in ports}
    shipcap = {r["ship_class"]: float(r["ship_capacity"]) for r in classes}
    n = {r["ship_class"]: float(r["ships_available"]) for r in classes}
    dist = {r["voyage"]: float(r["distance"]) for r in voyages_rows}

    v_ports = {v: [] for v in V}
    for r in vp_rows:
        v_ports[r["voyage"]].append(r["port"])

    VK = [(v, k) for v in V for k in K if all((k, p) in kp_set for p in v_ports[v])]
    VKP = [(v, k, p) for v, k in VK for p in v_ports[v]]

    z = {(v, k): f"z[{v},{k}]" for v, k in VK}
    y = {(v, k, p): f"y[{v},{k},{p}]" for v, k, p in VKP}

    variables = [{"name": z[v, k], "type": "integer", "lb": 0, "ub": n[k]} for v, k in VK]
    variables += [{"name": y[v, k, p], "type": "continuous", "lb": 0, "ub": None} for v, k, p in VKP]
    for m in ("voyages", "shipmiles", "manmiles"):
        variables.append({"name": m, "type": "continuous", "lb": None, "ub": None})

    obj = {
        "voyages": par["w1_voyage_weight"],
        "shipmiles": par["w2_ship_miles_weight"],
        "manmiles": par["w3_man_miles_weight"],
    }

    constraints = []
    for p in P:
        constraints.append({"name": f"demand[{p}]", "coefficients": {y[v, k, pp]: 1 for v, k, pp in VKP if pp == p}, "sense": ">=", "rhs": d[p]})
    for v, k in VK:
        coef = {y[vv, kk, p]: 1 for vv, kk, p in VKP if vv == v and kk == k}
        coef[z[v, k]] = -shipcap[k]
        constraints.append({"name": f"voycap[{v},{k}]", "coefficients": coef, "sense": "<=", "rhs": 0})
    for k in K:
        constraints.append({"name": f"shiplim[{k}]", "coefficients": {z[v, kk]: 1 for v, kk in VK if kk == k}, "sense": "<=", "rhs": n[k]})

    dv = {z[v, k]: -1 for v, k in VK}
    dv["voyages"] = 1
    constraints.append({"name": "dvoyages", "coefficients": dv, "sense": "=", "rhs": 0})

    ds = {z[v, k]: -dist[v] for v, k in VK}
    ds["shipmiles"] = 1
    constraints.append({"name": "dshipmiles", "coefficients": ds, "sense": "=", "rhs": 0})

    dm = {y[v, k, p]: -dist[v] for v, k, p in VKP}
    dm["manmiles"] = 1
    constraints.append({"name": "dmanmiles", "coefficients": dm, "sense": "=", "rhs": 0})

    return {"variables": variables, "objective": {"sense": "min", "coefficients": obj, "constant": 0}, "constraints": constraints}
