def build_model():
    d = read_json("data/instance.json")
    nodes, arcs, comms, fleets = [int(n) for n in d["nodes"]], d["arcs"], d["commodities"], d["fleet_types"]
    succ = {n: [] for n in nodes}
    pred = {n: [] for n in nodes}
    for a in arcs:
        succ[int(a["from"])].append(int(a["to"]))
        pred[int(a["to"])].append(int(a["from"]))

    x = {(int(kd["id"]), int(a["from"]), int(a["to"])): f"x_{kd['id']}_{a['from']}_{a['to']}" for kd in comms for a in arcs}
    y = {(int(fd["id"]), int(a["from"]), int(a["to"])): f"y_{fd['id']}_{a['from']}_{a['to']}" for fd in fleets for a in arcs}

    V = [{"name": nm, "type": "continuous", "lb": 0, "ub": None} for nm in x.values()]
    V += [{"name": nm, "type": "integer", "lb": 0, "ub": None} for nm in y.values()]

    obj = {
        **{x[int(kd["id"]), int(a["from"]), int(a["to"])]: float(a["flow_cost"]) for kd in comms for a in arcs},
        **{y[int(fd["id"]), int(a["from"]), int(a["to"])]: float(fd["fixed_cost"]) for fd in fleets for a in arcs},
    }

    rows = []
    for kd in comms:
        k, orig, dest, dem = int(kd["id"]), int(kd["origin"]), int(kd["destination"]), float(kd["demand"])
        for i in nodes:
            w = dem if i == orig else (-dem if i == dest else 0.0)
            co = {**{x[k, i, j]: 1 for j in succ[i] if j != i}, **{x[k, j, i]: -1 for j in pred[i] if j != i}}
            rows.append((co, "=", w))

    for fd in fleets:
        f = int(fd["id"])
        for i in nodes:
            co = {**{y[f, i, j]: 1 for j in succ[i] if j != i}, **{y[f, j, i]: -1 for j in pred[i] if j != i}}
            rows.append((co, "=", 0.0))

    for a in arcs:
        i, j = int(a["from"]), int(a["to"])
        co = {**{x[int(kd["id"]), i, j]: 1 for kd in comms}, **{y[int(fd["id"]), i, j]: -float(fd["capacity"]) for fd in fleets}}
        rows.append((co, "<=", 0.0))

    return {
        "variables": V,
        "objective": {"sense": "min", "coefficients": obj, "constant": 0},
        "constraints": [{"name": f"c{idx}", "coefficients": co, "sense": s, "rhs": b} for idx, (co, s, b) in enumerate(rows)],
    }
