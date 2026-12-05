def build_model():
    nrows = read_csv("data/nodes.csv")
    par = {r["parameter"]: float(r["value"]) for r in read_csv("data/parameters.csv")}
    k = int(par["num_facilities"])
    V = [int(r["node"]) for r in nrows]
    xp = {int(r["node"]): float(r["x"]) for r in nrows}
    yp = {int(r["node"]): float(r["y"]) for r in nrows}
    c = {(i, j): ((xp[j] - xp[i]) ** 2 + (yp[j] - yp[i]) ** 2) ** 0.5 for i in V for j in V}

    z = "z"
    y = {j: f"y[{j}]" for j in V}
    x = {(i, j): f"x[{i},{j}]" for i in V for j in V}

    variables = [{"name": z, "type": "continuous", "lb": 0.0, "ub": None}]
    variables += [{"name": y[j], "type": "binary", "lb": 0, "ub": 1} for j in V]
    variables += [{"name": x[i, j], "type": "binary", "lb": 0, "ub": 1} for i in V for j in V]

    constraints = []
    for i in V:
        constraints.append({"name": f"assign[{i}]", "coefficients": {x[i, j]: 1.0 for j in V}, "sense": "=", "rhs": 1.0})
        for j in V:
            constraints.append({"name": f"open[{i},{j}]", "coefficients": {x[i, j]: 1.0, y[j]: -1.0}, "sense": "<=", "rhs": 0.0})
            coef = {z: -1.0}
            if c[i, j] != 0.0:
                coef[x[i, j]] = c[i, j]
            constraints.append({"name": f"dist[{i},{j}]", "coefficients": coef, "sense": "<=", "rhs": 0.0})
    constraints.append({"name": "facilities", "coefficients": {y[j]: 1.0 for j in V}, "sense": "=", "rhs": float(k)})

    return {"variables": variables, "objective": {"sense": "min", "coefficients": {z: 1.0}, "constant": 0.0}, "constraints": constraints}
