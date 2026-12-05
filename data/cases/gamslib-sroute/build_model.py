def build_model():
    N = [r["city"] for r in read_csv("data/cities.csv")]
    length = {}
    for r in read_csv("data/roads.csv"):
        a, b, d = r["city_a"], r["city_b"], float(r["distance"])
        length[(a, b)] = max(length.get((a, b), 0.0), d)
        length[(b, a)] = max(length.get((b, a), 0.0), d)
    A = [(a, b) for a in N for b in N if (a, b) in length]

    variables = []
    obj = {}
    for s in N:
        for (a, b) in A:
            x = f"x[{s},{a},{b}]"
            variables.append({"name": x, "type": "continuous", "lb": 0, "ub": None})
            obj[x] = length[(a, b)]
    constraints = []
    for s in N:
        for j in N:
            if j == s:
                continue
            coef = {}
            for (a, b) in A:
                if b == j:
                    coef[f"x[{s},{a},{b}]"] = coef.get(f"x[{s},{a},{b}]", 0) + 1
                if a == j:
                    coef[f"x[{s},{a},{b}]"] = coef.get(f"x[{s},{a},{b}]", 0) - 1
            constraints.append({"name": f"nb[{s},{j}]", "coefficients": coef, "sense": ">=", "rhs": 1})
    return {"variables": variables, "objective": {"sense": "min", "coefficients": obj, "constant": 0}, "constraints": constraints}
