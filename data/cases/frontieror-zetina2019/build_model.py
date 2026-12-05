def build_model():
    d = read_json("data/instance.json")
    nn, nk = int(d["num_nodes"]), int(d["num_commodities"])
    arcs = [(int(i), int(j)) for i, j in d["arcs"]]
    fc, vc, com = d["fixed_costs"], d["variable_costs"], d["commodities"]

    ain = {n: [] for n in range(nn)}
    aout = {n: [] for n in range(nn)}
    for i, j in arcs:
        aout[i].append((i, j))
        ain[j].append((i, j))

    y, x = {}, {}
    variables = []
    obj = {}
    for i, j in arcs:
        nm = f"y[{i},{j}]"
        y[i, j] = nm
        variables.append({"name": nm, "type": "binary", "lb": 0, "ub": 1})
        obj[nm] = float(fc[f"{i}_{j}"])

    for k in range(nk):
        wk = float(com[k]["demand"])
        for i, j in arcs:
            nm = f"x[{k},{i},{j}]"
            x[k, i, j] = nm
            variables.append({"name": nm, "type": "continuous", "lb": 0, "ub": None})
            obj[nm] = wk * float(vc[f"{i}_{j}"][k])

    rows = []
    for k in range(nk):
        ok, dk = int(com[k]["origin"]), int(com[k]["destination"])
        for n in range(nn):
            rhs = -1.0 if n == ok else (1.0 if n == dk else 0.0)
            co = {x[k, i, j]: 1 for i, j in ain[n]}
            for i, j in aout[n]:
                co[x[k, i, j]] = co.get(x[k, i, j], 0) - 1
            rows.append((co, "=", rhs))

    for k in range(nk):
        for i, j in arcs:
            rows.append(({x[k, i, j]: 1, y[i, j]: -1}, "<=", 0))

    return {
        "variables": variables,
        "objective": {"sense": "min", "coefficients": obj, "constant": 0},
        "constraints": [
            {"name": f"c{idx}", "coefficients": co, "sense": s, "rhs": rhs}
            for idx, (co, s, rhs) in enumerate(rows)
        ],
    }
