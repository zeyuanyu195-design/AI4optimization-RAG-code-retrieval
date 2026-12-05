def build_model():
    d = read_json("data/instance.json")
    nV, dep = int(d["graph"]["num_nodes"]), int(d["depot"])
    nK, Q = int(d["fleet"]["num_vehicles"]), float(d["fleet"]["vehicle_capacity"])
    edges = d["edges"]
    V, K = list(range(nV)), list(range(nK))
    E = [int(e["edge_id"]) for e in edges]
    ER = [int(e["edge_id"]) for e in edges if e["is_required"]]
    ER_set = set(ER)
    M = float(len(ER))

    ep = {int(e["edge_id"]): (int(e["endpoints"][0]), int(e["endpoints"][1])) for e in edges}
    cost = {int(e["edge_id"]): float(e["cost"]) for e in edges}
    scost = {int(e["edge_id"]): float(e["service_cost"]) for e in edges}
    dem = {int(e["edge_id"]): float(e["demand"]) for e in edges}
    tgt = {eid: (ep[eid][1] if ep[eid][0] == dep else ep[eid][0]) for eid in ER}

    delta = {i: [] for i in V}
    deltaR = {i: [] for i in V}
    for eid in E:
        u, v = ep[eid]
        delta[u].append((eid, v))
        delta[v].append((eid, u))
        if eid in ER_set:
            deltaR[u].append(eid)
            deltaR[v].append(eid)

    x = {(k, e): f"x_{k}_{e}" for k in K for e in ER}
    y = {(k, e): f"y_{k}_{e}" for k in K for e in E}
    p = {(k, i): f"p_{k}_{i}" for k in K for i in V}
    f = {(k, e, a, b): f"f_{k}_{e}_{a}_{b}" for k in K for e in E for a, b in ((ep[e][0], ep[e][1]), (ep[e][1], ep[e][0]))}

    vars_list = [{"name": nm, "type": "binary", "lb": 0, "ub": 1} for nm in x.values()]
    vars_list += [{"name": nm, "type": "integer", "lb": 0, "ub": None} for nm in (*y.values(), *p.values())]
    vars_list += [{"name": nm, "type": "continuous", "lb": 0, "ub": None} for nm in f.values()]

    obj = {**{x[k, e]: scost[e] for k in K for e in ER}, **{y[k, e]: cost[e] for k in K for e in E}}

    rows = []
    for e in ER:
        rows.append(({x[k, e]: 1 for k in K}, "=", 1))
    for k in K:
        rows.append(({x[k, e]: dem[e] for e in ER}, "<=", Q))
        for i in V:
            co = {**{x[k, e]: 1 for e in deltaR[i]}, **{y[k, e]: 1 for e, _ in delta[i]}, p[k, i]: -2}
            rows.append((co, "=", 0))
            if i != dep:
                cf = {x[k, e]: -1 for e in ER if tgt[e] == i}
                for e, j in delta[i]:
                    cf[f[k, e, j, i]] = 1
                    cf[f[k, e, i, j]] = -1
                rows.append((cf, "=", 0))
        for e in E:
            u, v = ep[e]
            for a, b in ((u, v), (v, u)):
                co = {f[k, e, a, b]: 1, y[k, e]: -M}
                if e in ER_set:
                    co[x[k, e]] = -M
                rows.append((co, "<=", 0))

    return {
        "variables": vars_list,
        "objective": {"sense": "min", "coefficients": obj, "constant": 0},
        "constraints": [{"name": f"c{idx}", "coefficients": co, "sense": s, "rhs": b} for idx, (co, s, b) in enumerate(rows)],
    }
