def build_model():
    grid_rows = read_csv("data/grid.csv")
    params = {r["parameter"]: int(float(r["value"])) for r in read_csv("data/parameters.csv")}
    N = params["grid_size"]
    S = params["subgrid_size"]

    I = list(range(1, N + 1))
    B = list(range(1, N + 1, S))
    x = {(i, j, k): f"x[{i},{j},{k}]" for i in I for j in I for k in I}

    variables = [{"name": x[i, j, k], "type": "binary", "lb": 0, "ub": 1} for i in I for j in I for k in I]
    objective = {"sense": "min", "coefficients": {}, "constant": 0}
    constraints = []
    for i in I:
        for j in I:
            constraints.append({"name": f"cell[{i},{j}]", "coefficients": {x[i, j, k]: 1 for k in I}, "sense": "=", "rhs": 1})
    for ind in I:
        for k in I:
            constraints.append({"name": f"row[{ind},{k}]", "coefficients": {x[ind, j, k]: 1 for j in I}, "sense": "=", "rhs": 1})
            constraints.append({"name": f"col[{ind},{k}]", "coefficients": {x[i, ind, k]: 1 for i in I}, "sense": "=", "rhs": 1})
    for a in B:
        for b in B:
            for k in I:
                constraints.append({
                    "name": f"box[{a},{b},{k}]",
                    "coefficients": {x[r, c, k]: 1 for r in range(a, a + S) for c in range(b, b + S)},
                    "sense": "=",
                    "rhs": 1,
                })
    for r in grid_rows:
        i, j, d = int(r["row"]), int(r["col"]), int(r["given_digit"])
        if d != 0:
            constraints.append({"name": f"clue[{i},{j}]", "coefficients": {x[i, j, d]: 1}, "sense": "=", "rhs": 1})
    return {"variables": variables, "objective": objective, "constraints": constraints}
