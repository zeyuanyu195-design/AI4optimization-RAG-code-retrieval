def build_model():
    boxes = read_csv("data/boxes.csv")
    objects = read_csv("data/objects.csv")
    rules = read_csv("data/placement_rules.csv")

    B = [r["box_id"] for r in boxes]
    O = [r["object_id"] for r in objects]
    bx = {r["box_id"]: (float(r["x"]), float(r["y"])) for r in boxes}
    ox = {r["object_id"]: (float(r["x"]), float(r["y"])) for r in objects}

    x = {(i, j): f"x[{i},{j}]" for i in B for j in O}
    variables = [{"name": x[i, j], "type": "binary", "lb": 0, "ub": 1} for i in B for j in O]

    obj = {}
    for i in B:
        for j in O:
            dx = ox[j][0] - bx[i][0]
            dy = ox[j][1] - bx[i][1]
            obj[x[i, j]] = dx * dx + dy * dy

    rows = []
    for i in B:
        rows.append(({x[i, j]: 1 for j in O}, "=", 1))
    for j in O:
        rows.append(({x[i, j]: 1 for i in B}, "=", 1))

    n = len(B)
    for r in rules:
        rt, u, v = r["rule_type"], r["first_object"], r["second_object"]
        if rt == "immediate_left":
            rows.append(({x[B[0], v]: 1}, "=", 0))
            for k in range(1, n):
                rows.append(({x[B[k - 1], u]: 1, x[B[k], v]: -1}, ">=", 0))
        elif rt == "adjacent":
            rows.append(({x[B[0], u]: 1, x[B[1], v]: -1}, "<=", 0))
            for k in range(1, n - 1):
                rows.append(({x[B[k], u]: 1, x[B[k - 1], v]: -1, x[B[k + 1], v]: -1}, "<=", 0))
            rows.append(({x[B[n - 1], u]: 1, x[B[n - 2], v]: -1}, "<=", 0))

    constraints = [{"name": f"c{k}", "coefficients": c, "sense": s, "rhs": b} for k, (c, s, b) in enumerate(rows)]
    return {"variables": variables, "objective": {"sense": "min", "coefficients": obj, "constant": 0}, "constraints": constraints}
