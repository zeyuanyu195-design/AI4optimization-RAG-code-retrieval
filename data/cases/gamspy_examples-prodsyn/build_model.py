def build_model():
    pr = read_csv_rows("data/products.csv")[1:]
    sy = read_csv_rows("data/synergies.csv")[1:]
    par = {k: float(v) for k, v in read_csv_rows("data/parameters.csv")[1:]}
    I = [i for i, _, _ in pr]
    cost = {i: float(c) for i, c, _ in pr}
    prof = {i: float(p) for i, _, p in pr}
    syn = {(i, j): float(s) for i, j, s in sy}
    x = {i: f"launch[{i}]" for i in I}
    y = {(i, j): f"both[{i},{j}]" for i in I for j in I}
    V = [{"name": x[i], "type": "binary", "lb": 0, "ub": 1} for i in I] + [{"name": y[i, j], "type": "binary", "lb": 0, "ub": 1} for i in I for j in I]
    obj = {**{x[i]: prof[i] for i in I}, **{y[i, j]: v for (i, j), v in syn.items()}}
    C = [{"name": "spend", "coefficients": {x[i]: cost[i] for i in I}, "sense": "<=", "rhs": par["budget"]}]
    for i in I:
        for j in I:
            C.append({"name": f"u0[{i},{j}]", "coefficients": {y[i, j]: 1, x[i]: -1}, "sense": "<=", "rhs": 0})
            C.append({"name": f"u1[{i},{j}]", "coefficients": {y[i, j]: 1, x[j]: -1}, "sense": "<=", "rhs": 0})
            lo = {y[i, j]: 1, x[i]: -2} if i == j else {y[i, j]: 1, x[i]: -1, x[j]: -1}
            C.append({"name": f"lo[{i},{j}]", "coefficients": lo, "sense": ">=", "rhs": -1})
    return {"variables": V, "objective": {"sense": "max", "coefficients": obj, "constant": 0}, "constraints": C}
