def build_model():
    I = [r["index"] for r in read_csv("data/board_lines.csv")]
    n = len(I)

    x = {(i, j): f"x[{i},{j}]" for i in I for j in I}
    variables = [{"name": x[i, j], "type": "binary", "lb": 0, "ub": 1} for i in I for j in I]
    objective = {"sense": "max", "coefficients": {x[i, j]: 1.0 for i in I for j in I}, "constant": 0.0}

    constraints = []
    for i in I:
        constraints.append({"name": f"a[{i}]", "coefficients": {x[i, j]: 1.0 for j in I}, "sense": "=", "rhs": 1.0})
    for j in I:
        constraints.append({"name": f"b[{j}]", "coefficients": {x[i, j]: 1.0 for i in I}, "sense": "=", "rhs": 1.0})

    for s in range(1, 2 * n - 2):
        sh = s - n + 1
        fwd = {}
        bwd = {}
        for r in range(n):
            p = r + 1
            qf = p + sh
            if 1 <= qf <= n:
                fwd[x[I[r], I[qf - 1]]] = 1.0
            qb = n + 1 - p + sh
            if 1 <= qb <= n:
                bwd[x[I[r], I[qb - 1]]] = 1.0
        constraints.append({"name": f"c[{s}]", "coefficients": fwd, "sense": "<=", "rhs": 1.0})
        constraints.append({"name": f"d[{s}]", "coefficients": bwd, "sense": "<=", "rhs": 1.0})

    return {"variables": variables, "objective": objective, "constraints": constraints}
