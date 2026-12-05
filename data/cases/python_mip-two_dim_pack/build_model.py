def build_model():
    it_rows = read_csv("data/items.csv")
    par = {r["parameter"]: float(r["value"]) for r in read_csv("data/parameters.csv")}

    I = [int(r["item"]) for r in it_rows]
    w = {int(r["item"]): float(r["width"]) for r in it_rows}
    h = {int(r["item"]): float(r["height"]) for r in it_rows}
    W = par["strip_width"]

    S = {i: [j for j in I if h[j] <= h[i]] for i in I}
    G = {i: [j for j in I if h[j] >= h[i]] for i in I}

    x = {(i, j): f"x[{i},{j}]" for i in I for j in S[i]}
    variables = [{"name": x[i, j], "type": "binary", "lb": 0, "ub": 1} for i in I for j in S[i]]
    obj = {x[i, i]: h[i] for i in I}

    rows = []
    for i in I:
        rows.append(({x[j, i]: 1.0 for j in G[i]}, "=", 1.0))
    for i in I:
        co = {x[i, j]: w[j] for j in S[i] if j != i}
        co[x[i, i]] = -(W - w[i])
        rows.append((co, "<=", 0.0))

    constraints = [{"name": f"c{idx}", "coefficients": co, "sense": sn, "rhs": rh} for idx, (co, sn, rh) in enumerate(rows)]
    return {
        "variables": variables,
        "objective": {"sense": "min", "coefficients": obj, "constant": 0.0},
        "constraints": constraints,
    }
