def build_model():
    data = read_json("data/instance.json")
    dim = data["dimensions"]
    J, T, K, C = dim["num_items"], dim["num_periods"], dim["num_plants"], dim["num_customers"]
    K_j = [list(data["plant_capabilities"][j]) for j in range(J)]
    J_k = [[j for j in range(J) if k in K_j[j]] for k in range(K)]
    C_j = [[] for _ in range(J)]
    for c in range(C):
        for j in data["customer_item_demands"][c]:
            C_j[j].append(c)
    d, sc, pc, hc = data["demand"], data["setup_cost"], data["production_cost"], data["holding_cost"]
    st, pt, cap, f_k, tc = data["setup_time"], data["production_time"], data["capacity"], data["plant_opening_cost"], data["transportation_cost"]

    td = [[sum(float(d[j][c][t]) for c in C_j[j]) for t in range(T)] for j in range(J)]
    sd = {(j, t, ell): sum(td[j][s] for s in range(t, ell + 1)) for j in range(J) for t in range(T) for ell in range(t, T)}

    V, obj, rows = [], {}, []
    for j in range(J):
        for k in K_j[j]:
            un = f"U_{j}_{k}"
            V.append({"name": un, "type": "binary", "lb": 0, "ub": 1})
            tr = sum(float(d[j][c][t]) * float(tc[j][c][k][t]) for t in range(T) for c in C_j[j])
            if tr:
                obj[un] = tr
            rows.append(({un: 1.0, f"Z_{k}": -1.0}, "<=", 0.0))
            for t in range(T):
                yn = f"Y_{j}_{k}_{t}"
                V.append({"name": yn, "type": "binary", "lb": 0, "ub": 1})
                if sc[j][k][t]:
                    obj[yn] = float(sc[j][k][t])
                rows.append(({yn: 1.0, un: -1.0}, "<=", 0.0))
                sf = {yn: -1.0}
                for ell in range(t, T):
                    wn = f"W_{j}_{k}_{t}_{ell}"
                    V.append({"name": wn, "type": "continuous", "lb": 0.0, "ub": None})
                    hold = sum(sum(float(hc[j][k][p]) for p in range(t, s)) * td[j][s] for s in range(t + 1, ell + 1))
                    cv = float(pc[j][k][t]) * sd[j, t, ell] + hold
                    if cv:
                        obj[wn] = cv
                    sf[wn] = 1.0
                rows.append((sf, "<=", 0.0))
        rows.append(({f"U_{j}_{k}": 1.0 for k in K_j[j]}, "=", 1.0))
        rows.append(({f"W_{j}_{k}_0_{t}": 1.0 for k in K_j[j] for t in range(T)}, "=", 1.0))
        for t in range(1, T):
            for k in K_j[j]:
                co = {f"W_{j}_{k}_{ell}_{t-1}": 1.0 for ell in range(t)}
                co.update({f"W_{j}_{k}_{t}_{ell}": -1.0 for ell in range(t, T)})
                rows.append((co, "=", 0.0))
    for k in range(K):
        zn = f"Z_{k}"
        V.append({"name": zn, "type": "binary", "lb": 0, "ub": 1})
        if f_k[k]:
            obj[zn] = float(f_k[k])
        for t in range(T):
            co = {zn: -float(cap[k][t])}
            for j in J_k[k]:
                co[f"Y_{j}_{k}_{t}"] = float(st[j][k][t])
                for ell in range(t, T):
                    co[f"W_{j}_{k}_{t}_{ell}"] = float(pt[j][k][t]) * sd[j, t, ell]
            rows.append((co, "<=", 0.0))

    return {
        "variables": V,
        "objective": {"sense": "min", "coefficients": obj, "constant": 0.0},
        "constraints": [{"name": f"c{i}", "coefficients": c, "sense": s, "rhs": b} for i, (c, s, b) in enumerate(rows)],
    }
