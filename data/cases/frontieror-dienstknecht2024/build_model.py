def build_model():
    d = read_json("data/instance.json")
    P = int(d["problem_parameters"]["num_periods"])
    cons, trs = d["containers"], d["trades"]
    starts = sorted(
        {1}
        | {int(t["start_period"]) for t in trs if 2 <= int(t["start_period"]) <= P}
        | {int(c["availability_end"]) + 1 for c in cons if 2 <= int(c["availability_end"]) + 1 <= P}
    )
    m = len(starts)
    W = [(starts[k], starts[k + 1] if k + 1 < m else P + 1) for k in range(m)]
    adj = {(int(c["id"]), int(a)) for c in cons for a in c["adjacent_containers"] if int(c["id"]) < int(a)}
    tmap = {int(t["id"]): t for t in trs}
    Cw = [sorted(int(c["id"]) for c in cons if int(c["availability_start"]) <= sw and int(c["availability_end"]) >= fw - 1) for sw, fw in W]
    Cs = [set(Cw[i]) for i in range(m)]
    Jw = [[int(t["id"]) for t in trs if int(t["start_period"]) <= sw <= int(t["end_period"])] for sw, _ in W]
    Aw = [sorted((c1, c2) for c1, c2 in adj if c1 in Cs[i] and c2 in Cs[i]) for i in range(m)]
    As = [set(Aw[i]) for i in range(m)]
    Nw = [{c: [c2 for c2 in Cw[i] if c2 != c and (min(c, c2), max(c, c2)) in As[i]] for c in Cw[i]} for i in range(m)]

    x = {(c, j, i): f"x_{c}_{j}_{i}" for i in range(m) for j in Jw[i] for c in Cw[i]}
    y = {(c1, c2, j, i): f"y_{c1}_{c2}_{j}_{i}" for i in range(m) for j in Jw[i] for c1, c2 in Aw[i]}
    z = {(c, j, i): f"z_{c}_{j}_{i}" for i in range(m) for j in Jw[i] for c in Cw[i]}
    f = {(u, v, j, i): f"f_{u}_{v}_{j}_{i}" for i in range(m) for j in Jw[i] for c1, c2 in Aw[i] for u, v in ((c1, c2), (c2, c1))}
    r = {(j, i): f"r_{j}_{i}" for i in range(1, m) for j in Jw[i] if int(tmap[j]["start_period"]) < W[i][0]}

    V = [{"name": nm, "type": "binary", "lb": 0, "ub": 1} for nm in (*x.values(), *y.values(), *z.values())]
    V += [{"name": nm, "type": "continuous", "lb": 0, "ub": None} for nm in f.values()]
    V += [{"name": nm, "type": "continuous", "lb": 0, "ub": 1} for nm in r.values()]

    rows = []
    for i in range(m):
        for j in Jw[i]:
            nj, dm = float(tmap[j]["container_demand"]), float(tmap[j]["max_dispersion"])
            rows.append(({x[c, j, i]: 1 for c in Cw[i]}, "=", nj))
            rows.append(({z[c, j, i]: 1 for c in Cw[i]}, "<=", dm))
            for c in Cw[i]:
                rows.append(({z[c, j, i]: 1, x[c, j, i]: -1}, "<=", 0))
                co = {z[c, j, i]: nj, x[c, j, i]: -1}
                for c2 in Nw[i][c]:
                    co[f[c2, c, j, i]] = 1
                    co[f[c, c2, j, i]] = -1
                rows.append((co, ">=", 0))
            for c1, c2 in Aw[i]:
                rows.append(({y[c1, c2, j, i]: 1, x[c1, j, i]: -1}, "<=", 0))
                rows.append(({y[c1, c2, j, i]: 1, x[c2, j, i]: -1}, "<=", 0))
                rows.append(({y[c1, c2, j, i]: 1, z[c2, j, i]: 1}, "<=", 1))
                rows.append(({f[c1, c2, j, i]: 1, y[c1, c2, j, i]: -nj}, "<=", 0))
                rows.append(({f[c2, c1, j, i]: 1, y[c1, c2, j, i]: -nj}, "<=", 0))
        if Jw[i]:
            for c in Cw[i]:
                rows.append(({x[c, j, i]: 1 for j in Jw[i]}, "<=", 1))

    for i in range(1, m):
        for j in Jw[i]:
            if int(tmap[j]["start_period"]) < W[i][0]:
                for c in Cw[i]:
                    co = {x[c, j, i]: 1, r[j, i]: -1}
                    if c in Cs[i - 1]:
                        co[x[c, j, i - 1]] = -1
                    rows.append((co, "<=", 0))

    return {
        "variables": V,
        "objective": {"sense": "min", "coefficients": {nm: 1 for nm in r.values()}, "constant": 0},
        "constraints": [{"name": f"c{k}", "coefficients": co, "sense": s, "rhs": b} for k, (co, s, b) in enumerate(rows)],
    }
