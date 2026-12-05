def build_model():
    params = {r["parameter"]: int(float(r["value"])) for r in read_csv("data/parameters.csv")}
    N = params["board_size"]
    I = list(range(1, N + 1))
    K = list(range(-(N - 1), N))
    x = {(r, c): f"x[{r},{c}]" for r in I for c in I}

    variables = [{"name": x[r, c], "type": "binary", "lb": 0, "ub": 1} for r in I for c in I]
    objective = {"sense": "min", "coefficients": {}, "constant": 0}
    constraints = []
    for i in I:
        constraints.append({"name": f"row[{i}]", "coefficients": {x[i, c]: 1 for c in I}, "sense": "=", "rhs": 1})
        constraints.append({"name": f"col[{i}]", "coefficients": {x[r, i]: 1 for r in I}, "sense": "=", "rhs": 1})
    for k in K:
        constraints.append({"name": f"diag[{k}]", "coefficients": {x[r, c]: 1 for r in I for c in I if c - r == k}, "sense": "<=", "rhs": 1})
        constraints.append({"name": f"antidiag[{k}]", "coefficients": {x[r, c]: 1 for r in I for c in I if r + c - (N + 1) == k}, "sense": "<=", "rhs": 1})
    return {"variables": variables, "objective": objective, "constraints": constraints}
