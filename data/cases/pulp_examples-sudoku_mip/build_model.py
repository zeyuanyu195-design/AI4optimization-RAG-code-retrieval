def build_model():
    cl = read_csv("data/clues.csv")
    par = {r["parameter"]: int(float(r["value"])) for r in read_csv("data/parameters.csv")}
    N, S = par["grid_size"], par["box_size"]
    I = list(range(1, N + 1))
    nb = N // S
    x = {(v, r, c): f"x[{v},{r},{c}]" for v in I for r in I for c in I}

    variables = [{"name": x[v, r, c], "type": "binary", "lb": 0, "ub": 1} for v in I for r in I for c in I]
    constraints = []
    for r in I:
        for c in I:
            constraints.append({"name": f"cell[{r},{c}]", "coefficients": {x[v, r, c]: 1 for v in I}, "sense": "=", "rhs": 1})
    for v in I:
        for r in I:
            constraints.append({"name": f"row[{v},{r}]", "coefficients": {x[v, r, c]: 1 for c in I}, "sense": "=", "rhs": 1})
        for c in I:
            constraints.append({"name": f"col[{v},{c}]", "coefficients": {x[v, r, c]: 1 for r in I}, "sense": "=", "rhs": 1})
        for p in range(nb):
            for q in range(nb):
                co = {x[v, S * p + k + 1, S * q + m + 1]: 1 for k in range(S) for m in range(S)}
                constraints.append({"name": f"box[{v},{p},{q}]", "coefficients": co, "sense": "=", "rhs": 1})
    for u in cl:
        v, r, c = int(u["value"]), int(u["row"]), int(u["col"])
        constraints.append({"name": f"clue[{v},{r},{c}]", "coefficients": {x[v, r, c]: 1}, "sense": "=", "rhs": 1})
    return {"variables": variables, "objective": {"sense": "min", "coefficients": {}, "constant": 0}, "constraints": constraints}
