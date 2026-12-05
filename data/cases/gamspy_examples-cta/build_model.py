def build_model():
    r_rows = read_csv("data/rows.csv")
    c_rows = read_csv("data/columns.csv")
    p_rows = read_csv("data/planes.csv")
    cell_rows = read_csv("data/cells.csv")
    par = {r["parameter"]: float(r["value"]) for r in read_csv("data/parameters.csv")}

    I = [r["row"] for r in r_rows]
    J = [r["column"] for r in c_rows]
    K = [r["plane"] for r in p_rows]
    i_tot = [r["row"] for r in r_rows if r["is_total"] == "1"][0]
    j_tot = [r["column"] for r in c_rows if r["is_total"] == "1"][0]
    k_tot = [r["plane"] for r in p_rows if r["is_total"] == "1"][0]
    M = par["big_m_multiplier"]

    V, S, dat, pro = [], [], {}, {}
    for r in cell_rows:
        i, j, k = r["row"], r["column"], r["plane"]
        val, pr = float(r["value"]), float(r["protection_level"])
        V.append((i, j, k))
        dat[i, j, k] = val
        if pr > 0:
            S.append((i, j, k))
            pro[i, j, k] = pr

    T = {(i, j, k): f"t[{i},{j},{k}]" for i in I for j in J for k in K}
    AP = {v: f"adjp[{v[0]},{v[1]},{v[2]}]" for v in V}
    AN = {v: f"adjn[{v[0]},{v[1]},{v[2]}]" for v in V}
    B = {s: f"b[{s[0]},{s[1]},{s[2]}]" for s in S}

    C = "continuous"
    variables = [{"name": T[i, j, k], "type": C, "lb": None, "ub": None} for i in I for j in J for k in K]
    variables += [{"name": AP[v], "type": C, "lb": 0, "ub": None} for v in V]
    variables += [{"name": AN[v], "type": C, "lb": 0, "ub": None} for v in V]
    variables += [{"name": B[s], "type": "binary", "lb": 0, "ub": 1} for s in S]

    obj = {**{AP[v]: 1.0 for v in V}, **{AN[v]: 1.0 for v in V}}
    constraints = []

    for v in V:
        constraints.append({
            "name": f"defadj[{v[0]},{v[1]},{v[2]}]",
            "coefficients": {T[v]: 1.0, AP[v]: -1.0, AN[v]: 1.0},
            "sense": "=",
            "rhs": dat[v],
        })

    for i in I:
        for k in K:
            co = {T[i, j_tot, k]: -2.0}
            for j in J:
                if (i, j, k) in dat:
                    co[T[i, j, k]] = co.get(T[i, j, k], 0.0) + 1.0
            constraints.append({"name": f"addrow[{i},{k}]", "coefficients": co, "sense": "=", "rhs": 0.0})

    for j in J:
        for k in K:
            co = {T[i_tot, j, k]: -2.0}
            for i in I:
                if (i, j, k) in dat:
                    co[T[i, j, k]] = co.get(T[i, j, k], 0.0) + 1.0
            constraints.append({"name": f"addcol[{j},{k}]", "coefficients": co, "sense": "=", "rhs": 0.0})

    for i in I:
        for j in J:
            co = {T[i, j, k_tot]: -2.0}
            for k in K:
                if (i, j, k) in dat:
                    co[T[i, j, k]] = co.get(T[i, j, k], 0.0) + 1.0
            constraints.append({"name": f"addpla[{i},{j}]", "coefficients": co, "sense": "=", "rhs": 0.0})

    for s in S:
        ps = pro[s]
        tag = f"{s[0]},{s[1]},{s[2]}"
        constraints.append({"name": f"pmin[{tag}]", "coefficients": {AN[s]: 1.0, B[s]: ps}, "sense": ">=", "rhs": ps})
        constraints.append({"name": f"pmax[{tag}]", "coefficients": {AP[s]: 1.0, B[s]: -ps}, "sense": ">=", "rhs": 0.0})
        constraints.append({"name": f"pminx[{tag}]", "coefficients": {AN[s]: 1.0, B[s]: M * ps}, "sense": "<=", "rhs": M * ps})
        constraints.append({"name": f"pmaxx[{tag}]", "coefficients": {AP[s]: 1.0, B[s]: -M * ps}, "sense": "<=", "rhs": 0.0})

    return {"variables": variables, "objective": {"sense": "min", "coefficients": obj, "constant": 0.0}, "constraints": constraints}
