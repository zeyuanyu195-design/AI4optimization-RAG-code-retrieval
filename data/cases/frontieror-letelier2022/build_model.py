def build_model():
    inst = read_json("data/instance.json")
    par = inst["parameters"]
    T, W, L_par = int(par["T"]), float(par["W"]), par["L"]
    src, snk = inst["source_item_id"], inst["sink_item_id"]
    real = [it for it in inst["items"] if it["type"] == "treatment"]
    V = [it["item_id"] for it in real]
    V_set = set(V)
    wt = {it["item_id"]: float(it["weight"]) for it in real}
    nb = len(V) if L_par == "infinity" else int(L_par)
    P = list(range(1, T + 1))
    B = list(range(nb))
    nodes = [it["item_id"] for it in inst["items"]]

    dist = {(i, i): 0 for i in nodes}
    for a in inst["arcs"]:
        u0, v0, lg = a["from"], a["to"], a["lag"]
        if (u0, v0) not in dist or lg > dist[u0, v0]:
            dist[u0, v0] = lg
    for k in nodes:
        for i in nodes:
            if (i, k) in dist:
                dik = dist[i, k]
                for j in nodes:
                    if (k, j) in dist:
                        cand = dik + dist[k, j]
                        if (i, j) not in dist or cand > dist[i, j]:
                            dist[i, j] = cand

    fp = {}
    for i in V:
        es = max(1, dist[src, i]) if (src, i) in dist else 1
        ls = min(T, T + 1 - dist[i, snk]) if (i, snk) in dist else T
        fp[i] = [p for p in P if es <= p <= ls]

    x = {(i, b, p): f"x_{i}_{b}_{p}" for i in V for b in B for p in fp[i]}
    u = {(b, p): f"u_{b}_{p}" for b in B for p in P}
    names = [x[i, b, p] for i in V for b in B for p in fp[i]] + [u[b, p] for b in B for p in P]
    variables = [{"name": nm, "type": "binary", "lb": 0, "ub": 1} for nm in names]
    obj = {u[b, p]: 1.0 for b in B for p in P}

    rows = []
    for i in V:
        rows.append(({x[i, b, p]: 1.0 for b in B for p in fp[i]}, "=", 1.0))
    for b in B:
        for p in P:
            ip = [i for i in V if p in fp[i]]
            if ip:
                co = {x[i, b, p]: wt[i] for i in ip}
                co[u[b, p]] = -W
                rows.append((co, "<=", 0.0))
    for a in inst["arcs"]:
        ia, ja, lg = a["from"], a["to"], a["lag"]
        if ia in V_set and ja in V_set:
            co = {}
            for p in fp[ia]:
                for b in B:
                    co[x[ia, b, p]] = co.get(x[ia, b, p], 0.0) + float(p)
            for p in fp[ja]:
                for b in B:
                    co[x[ja, b, p]] = co.get(x[ja, b, p], 0.0) - float(p)
            rows.append((co, "<=", float(-lg)))
    for p in P:
        for b in range(nb - 1):
            rows.append(({u[b, p]: 1.0, u[b + 1, p]: -1.0}, ">=", 0.0))

    constraints = [{"name": f"c{k}", "coefficients": c, "sense": s, "rhs": r} for k, (c, s, r) in enumerate(rows)]
    return {"variables": variables, "objective": {"sense": "min", "coefficients": obj, "constant": 0.0}, "constraints": constraints}
