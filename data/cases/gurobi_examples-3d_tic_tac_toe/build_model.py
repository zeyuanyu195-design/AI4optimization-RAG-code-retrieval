def build_model():
    params = {r["parameter"]: int(float(r["value"])) for r in read_csv("data/parameters.csv")}
    n = params["board_size"]
    num_x = params["num_x"]

    lines = []
    for i in range(n):
        for j in range(n):
            for k in range(n):
                if i == 0:
                    lines.append(tuple((t, j, k) for t in range(n)))
                if j == 0:
                    lines.append(tuple((i, t, k) for t in range(n)))
                if k == 0:
                    lines.append(tuple((i, j, t) for t in range(n)))
                if i == 0 and j == 0:
                    lines.append(tuple((t, t, k) for t in range(n)))
                if i == 0 and j == n - 1:
                    lines.append(tuple((t, n - 1 - t, k) for t in range(n)))
                if i == 0 and k == 0:
                    lines.append(tuple((t, j, t) for t in range(n)))
                if i == 0 and k == n - 1:
                    lines.append(tuple((t, j, n - 1 - t) for t in range(n)))
                if j == 0 and k == 0:
                    lines.append(tuple((i, t, t) for t in range(n)))
                if j == 0 and k == n - 1:
                    lines.append(tuple((i, t, n - 1 - t) for t in range(n)))
    lines.append(tuple((t, t, t) for t in range(n)))
    lines.append(tuple((n - 1 - t, t, t) for t in range(n)))
    lines.append(tuple((t, n - 1 - t, t) for t in range(n)))
    lines.append(tuple((t, t, n - 1 - t) for t in range(n)))

    cells = [(i, j, k) for i in range(n) for j in range(n) for k in range(n)]
    x = {c: f"isX[{c[0]},{c[1]},{c[2]}]" for c in cells}
    y = {idx: f"isLine[{idx}]" for idx in range(len(lines))}

    variables = [{"name": x[c], "type": "binary", "lb": 0, "ub": 1} for c in cells]
    variables += [{"name": y[idx], "type": "binary", "lb": 0, "ub": 1} for idx in range(len(lines))]
    objective = {"sense": "min", "coefficients": {y[idx]: 1 for idx in range(len(lines))}, "constant": 0}

    constraints = [{"name": "x_count", "coefficients": {x[c]: 1 for c in cells}, "sense": "=", "rhs": num_x}]
    for idx, ln in enumerate(lines):
        c_lo = {x[c]: 1 for c in ln}
        c_lo[y[idx]] = 1
        constraints.append({"name": f"not_all_O[{idx}]", "coefficients": c_lo, "sense": ">=", "rhs": 1})
        c_hi = {x[c]: 1 for c in ln}
        c_hi[y[idx]] = -(n - 2)
        constraints.append({"name": f"not_all_X[{idx}]", "coefficients": c_hi, "sense": "<=", "rhs": n - 1})

    return {"variables": variables, "objective": objective, "constraints": constraints}
