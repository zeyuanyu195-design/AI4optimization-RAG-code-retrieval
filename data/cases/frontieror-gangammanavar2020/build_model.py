def build_model():
    inst = read_json("data/instance.json")
    N = int(inst["N"])
    sec = inst["second_stage"]
    hc, pc = [float(x) for x in sec["holding_costs"]], [float(x) for x in sec["penalty_costs"]]
    dd = sec["demand_distribution"]
    S, dem, pr = int(dd["num_scenarios"]), dd["scenarios"], [float(x) for x in dd["probabilities"]]
    c_sc = {(int(r["scenario"]), int(r["from_retailer"]), int(r["to_retailer"])): float(r["cost"]) for r in read_csv("data/scenario_costs.csv")}
    I, OM = list(range(N)), list(range(S))
    s = {i: f"s_{i}" for i in I}
    e = {(w, i): f"e_{w}_{i}" for w in OM for i in I}
    f = {(w, i): f"f_{w}_{i}" for w in OM for i in I}
    q = {(w, i): f"q_{w}_{i}" for w in OM for i in I}
    rv = {(w, i): f"r_{w}_{i}" for w in OM for i in I}
    t = {(w, i, j): f"t_{w}_{i}_{j}" for w in OM for i in I for j in I if i != j}
    V = [{"name": nm, "type": "continuous", "lb": 0, "ub": None} for nm in (*s.values(), *e.values(), *f.values(), *q.values(), *rv.values(), *t.values())]
    obj = {}
    rows = []
    for w in OM:
        pw, dw = pr[w], [float(x) for x in dem[w]]
        for i in I:
            obj[e[w, i]] = pw * hc[i]
            obj[rv[w, i]] = pw * pc[i]
            for j in I:
                if i != j:
                    obj[t[w, i, j]] = pw * c_sc[w, i, j]
            rows.append(({**{t[w, i, j]: 1 for j in I if j != i}, f[w, i]: 1, e[w, i]: 1, s[i]: -1}, "=", 0))
            rows.append(({**{t[w, j, i]: 1 for j in I if j != i}, f[w, i]: 1, rv[w, i]: 1}, "=", dw[i]))
            rows.append(({e[w, i]: 1, q[w, i]: 1, s[i]: -1}, "=", 0))
        rows.append(({**{rv[w, i]: 1 for i in I}, **{q[w, i]: 1 for i in I}}, "=", sum(dw)))
    return {
        "variables": V,
        "objective": {"sense": "min", "coefficients": obj, "constant": 0},
        "constraints": [{"name": f"c{k}", "coefficients": co, "sense": sn, "rhs": b} for k, (co, sn, b) in enumerate(rows)],
    }
