def build_model():
    d = read_json("data/instance.json")
    par = d["parameters"]
    n_tot, H = int(par["total_vertices"]), int(par["H"])
    pb = [float(x) for x in par["period_boundaries"]]
    dep = int(d["depot"]["index"])
    L_raw, v_raw = d["arcs"]["distances"], d["arcs"]["speeds_v_ijh"]

    C = [v for v in range(n_tot) if v != dep]
    ret = n_tot
    orig = {0: dep, ret: dep, **{c: c for c in C}}
    A = [(0, j) for j in C] + [(i, j) for i in C for j in C if i != j] + [(i, ret) for i in C]
    P = list(range(H))
    Varr = C + [ret]

    L = {(i, j): float(L_raw[orig[i]][orig[j]]) for i, j in A}
    vel = {(i, j, h): float(v_raw[orig[i]][orig[j]][h]) for i, j in A for h in P}
    min_v = min(v for v in vel.values() if v > 1e-12)
    t_max = max(pb[H], sum(max(L[i, j] for a, j in A if a == i) for i in [0] + C) / min_v)
    U = [pb[h + 1] - pb[h] if h < H - 1 else max(pb[H] - pb[H - 1], t_max - pb[H - 1]) for h in P]

    out_n = {i: [] for i in [0] + C}
    in_n = {j: [] for j in Varr}
    for i, j in A:
        out_n[i].append(j)
        in_n[j].append(i)

    x = {(i, j): f"x_{i}_{j}" for i, j in A}
    tau = {(i, j, h): f"tau_{i}_{j}_{h}" for i, j in A for h in P}
    S = {(i, j, h): f"S_{i}_{j}_{h}" for i in C for j in out_n[i] for h in P}
    q = {(i, h): f"q_{i}_{h}" for i in Varr for h in range(H - 1)}

    vars_list = [{"name": nm, "type": "binary", "lb": 0, "ub": 1} for nm in (*x.values(), *q.values())]
    vars_list += [{"name": nm, "type": "continuous", "lb": 0, "ub": None} for nm in (*tau.values(), *S.values())]

    rows = []
    for i in [0] + C:
        rows.append(({x[i, j]: 1 for j in out_n[i]}, "=", 1))
    for j in Varr:
        rows.append(({x[i, j]: 1 for i in in_n[j]}, "=", 1))
    for idx, i in enumerate(C):
        for j in C[idx + 1:]:
            rows.append(({x[i, j]: 1, x[j, i]: 1}, "<=", 1))

    for i, j in A:
        rows.append(({**{tau[i, j, h]: vel[i, j, h] for h in P}, x[i, j]: -L[i, j]}, "=", 0))
        for h in P:
            rows.append(({tau[i, j, h]: 1, x[i, j]: -U[h]}, "<=", 0))
            if i != 0:
                rows.append(({S[i, j, h]: 1, x[i, j]: -U[h]}, "<=", 0))

    for k in C:
        for h in P:
            co = {**{S[k, j, h]: 1 for j in out_n[k]}, **{tau[i, k, h]: -1 for i in in_n[k]}}
            for i in in_n[k]:
                if i != 0:
                    co[S[i, k, h]] = -1
            rows.append((co, "=", 0))

    rows.append(({tau[i, j, 0]: 1 for i, j in A}, "<=", U[0]))
    for i in Varr:
        for h in P:
            sh = {S[i, j, h]: 1 for j in out_n[i]} if i != ret else {tau[a, b, h]: 1 for a, b in A}
            if h < H - 1:
                rows.append(({**sh, q[i, h]: -U[h]}, ">=", 0))
            if h >= 1:
                rows.append(({**sh, q[i, h - 1]: -U[h]}, "<=", 0))
            if 1 <= h < H - 1:
                rows.append(({q[i, h]: 1, q[i, h - 1]: -1}, "<=", 0))

    return {
        "variables": vars_list,
        "objective": {"sense": "min", "coefficients": {nm: 1 for nm in tau.values()}, "constant": 0},
        "constraints": [{"name": f"c{m}", "coefficients": co, "sense": s, "rhs": b} for m, (co, s, b) in enumerate(rows)],
    }
