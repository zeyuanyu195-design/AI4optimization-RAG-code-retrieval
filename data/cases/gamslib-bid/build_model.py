def build_model():
    V = [r["vendor"] for r in read_csv("data/vendors.csv")]
    S = [r["segment"] for r in read_csv("data/segments.csv")]
    params = {r["parameter"]: float(r["value"]) for r in read_csv("data/parameters.csv")}
    req = params["requirement"]

    setup, price, qmin, qmax, VS = {}, {}, {}, {}, []
    for r in read_csv("data/bids.csv"):
        vs = (r["vendor"], r["segment"])
        qm = float(r["q_max"])
        if qm > 0:
            VS.append(vs)
            setup[vs] = float(r["setup"])
            price[vs] = float(r["price"])
            qmin[vs] = float(r["q_min"])
            qmax[vs] = qm

    vs_set = set(VS)
    for v in V:
        for s_cur, s_nxt in zip(S, S[1:]):
            if (v, s_cur) in vs_set and (v, s_nxt) in vs_set:
                setup[v, s_nxt] = setup[v, s_cur] + qmax[v, s_cur] * (price[v, s_cur] - price[v, s_nxt])

    x = {vs: f"pl[{vs[0]},{vs[1]}]" for vs in VS}
    y = {vs: f"plb[{vs[0]},{vs[1]}]" for vs in VS}

    variables = [{"name": x[vs], "type": "continuous", "lb": 0.0, "ub": None} for vs in VS]
    variables.extend([{"name": y[vs], "type": "binary", "lb": 0, "ub": 1} for vs in VS])

    obj_coeff = {}
    for vs in VS:
        obj_coeff[x[vs]] = price[vs]
        if setup[vs] != 0.0:
            obj_coeff[y[vs]] = setup[vs]
    objective = {"sense": "min", "coefficients": obj_coeff, "constant": 0.0}

    constraints = [{
        "name": "demand",
        "coefficients": {x[vs]: 1.0 for vs in VS},
        "sense": "=",
        "rhs": req,
    }]
    for vs in VS:
        c_min = {x[vs]: 1.0}
        if qmin[vs] != 0.0:
            c_min[y[vs]] = -qmin[vs]
        constraints.append({"name": f"minpl[{vs[0]},{vs[1]}]", "coefficients": c_min, "sense": ">=", "rhs": 0.0})
        constraints.append({
            "name": f"maxpl[{vs[0]},{vs[1]}]",
            "coefficients": {x[vs]: 1.0, y[vs]: -qmax[vs]},
            "sense": "<=",
            "rhs": 0.0,
        })
    for v in V:
        v_segs = [vs for vs in VS if vs[0] == v]
        if v_segs:
            constraints.append({
                "name": f"oneonly[{v}]",
                "coefficients": {y[vs]: 1.0 for vs in v_segs},
                "sense": "<=",
                "rhs": 1.0,
            })

    return {"variables": variables, "objective": objective, "constraints": constraints}
