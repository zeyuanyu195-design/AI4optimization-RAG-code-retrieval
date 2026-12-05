def build_model():
    V = [r["node"] for r in read_csv("data/nodes.csv")]
    r0, V0 = V[0], V[1:]
    c = {(r["from_node"], r["to_node"]): float(r["cost"]) for r in read_csv("data/arc_costs.csv") if r["from_node"] != r["to_node"]}
    A = [(i, j) for i in V for j in V if i != j]
    F = [(i, j, k) for i, j in A if j != r0 for k in V0 if i != k]
    fset = set(F)

    x = {(i, j): f"x[{i},{j}]" for i, j in A}
    f = {(i, j, k): f"f[{i},{j},{k}]" for i, j, k in F}

    variables = [{"name": x[i, j], "type": "binary", "lb": 0, "ub": 1} for i, j in A]
    variables += [{"name": f[i, j, k], "type": "continuous", "lb": 0, "ub": 1} for i, j, k in F]

    objective = {"sense": "min", "coefficients": {x[i, j]: c[i, j] for i, j in A}, "constant": 0}

    constraints = []
    for i in V:
        constraints.append({"name": f"out[{i}]", "coefficients": {x[i, j]: 1 for j in V if j != i}, "sense": "=", "rhs": 1})
        constraints.append({"name": f"in[{i}]", "coefficients": {x[j, i]: 1 for j in V if j != i}, "sense": "=", "rhs": 1})

    for k in V0:
        constraints.append({"name": f"fout[{k}]", "coefficients": {f[r0, i, k]: 1 for i in V0 if (r0, i, k) in fset}, "sense": "=", "rhs": 1})
        constraints.append({"name": f"fin[{k}]", "coefficients": {f[i, k, k]: 1 for i in V if (i, k, k) in fset}, "sense": "=", "rhs": 1})
        for i in V0:
            if i != k:
                co = {f[j, i, k]: 1 for j in V if (j, i, k) in fset}
                for j in V:
                    if (i, j, k) in fset:
                        co[f[i, j, k]] = -1
                constraints.append({"name": f"fcons[{i},{k}]", "coefficients": co, "sense": "=", "rhs": 0})

    for i, j, k in F:
        constraints.append({"name": f"fub[{i},{j},{k}]", "coefficients": {f[i, j, k]: 1, x[i, j]: -1}, "sense": "<=", "rhs": 0})

    return {"variables": variables, "objective": objective, "constraints": constraints}
