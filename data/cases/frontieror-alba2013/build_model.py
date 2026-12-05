def build_model():
    d = read_json("data/instance.json")
    par = d["parameters"]
    n, s, l = int(par["num_requests_n"]), int(par["num_stacks_s"]), float(par["stack_height_l"])
    cM = {"P": d["pickup_region"]["distance_matrix"], "D": d["delivery_region"]["distance_matrix"]}
    V, R, K, TS = list(range(n + 1)), list(range(1, n + 1)), list(range(1, s + 1)), ("P", "D")

    x = {(t, i, j): f"x{t}_{i}_{j}" for t in TS for i in V for j in V if i != j}
    o = {(t, i, j): f"o{t}_{i}_{j}" for t in TS for i in R for j in R if i != j}
    z = {(i, k): f"z_{i}_{k}" for i in R for k in K}

    vars_list = [{"name": nm, "type": "binary", "lb": 0, "ub": 1} for nm in (*x.values(), *o.values(), *z.values())]
    obj = {x[t, i, j]: float(cM[t][i][j]) for t, i, j in x}

    rows = []
    for t in TS:
        for i in V:
            rows.append(({x[t, i, j]: 1 for j in V if j != i}, "=", 1))
            rows.append(({x[t, j, i]: 1 for j in V if j != i}, "=", 1))
        for i in R:
            for j in R:
                if i < j:
                    rows.append(({o[t, i, j]: 1, o[t, j, i]: 1}, "=", 1))
                if i != j:
                    rows.append(({x[t, i, j]: 1, o[t, i, j]: -1}, "<=", 0))
                    rows.append(({x[t, 0, i]: 1, o[t, i, j]: -1}, "<=", 0))
                    rows.append(({x[t, j, 0]: 1, o[t, i, j]: -1}, "<=", 0))
                    for q in R:
                        if q != i and q != j:
                            rows.append(({o[t, i, j]: 1, o[t, j, q]: 1, o[t, i, q]: -1}, "<=", 1))

    for i in R:
        rows.append(({z[i, k]: 1 for k in K}, "=", 1))
    for k in K:
        rows.append(({z[i, k]: 1 for i in R}, "<=", l))
    for i in R:
        for j in R:
            if i != j:
                for k in K:
                    rows.append(({z[i, k]: 1, z[j, k]: 1, o["P", i, j]: 1, o["D", i, j]: 1}, "<=", 3))

    return {
        "variables": vars_list,
        "objective": {"sense": "min", "coefficients": obj, "constant": 0},
        "constraints": [{"name": f"c{m}", "coefficients": co, "sense": sn, "rhs": b} for m, (co, sn, b) in enumerate(rows)],
    }
