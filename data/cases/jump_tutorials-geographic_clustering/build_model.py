def build_model():
    cities = read_csv("data/cities.csv")
    dist_rows = read_csv("data/distances.csv")
    params = {r["parameter"]: float(r["value"]) for r in read_csv("data/parameters.csv")}
    K = list(range(1, int(params["num_groups"]) + 1))
    dev = params["max_population_deviation_millions"]
    I = [r["city"] for r in cities]
    pop = {r["city"]: float(r["population_millions"]) for r in cities}
    P = sum(pop.values()) / len(K)
    dist = {}
    for r in dist_rows:
        dist[(r["city_i"], r["city_j"])] = float(r["distance_km"])
        dist[(r["city_j"], r["city_i"])] = float(r["distance_km"])
    pairs = [(I[a], I[b]) for a in range(len(I)) for b in range(a + 1)]
    x = {(i, k): f"x[{i},{k}]" for i in I for k in K}
    z = {(i, j): f"z[{i},{j}]" for (i, j) in pairs}
    q = {k: f"population_diff[{k}]" for k in K}

    variables = [{"name": x[i, k], "type": "binary", "lb": 0, "ub": 1} for i in I for k in K]
    variables += [{"name": z[p], "type": "binary", "lb": 0, "ub": 1} for p in pairs]
    variables += [{"name": q[k], "type": "continuous", "lb": -dev, "ub": dev} for k in K]
    objective = {"sense": "min", "coefficients": {z[(i, j)]: dist.get((i, j), 0.0) for (i, j) in pairs}, "constant": 0}
    constraints = []
    for i in I:
        constraints.append({"name": f"assign[{i}]", "coefficients": {x[i, k]: 1 for k in K}, "sense": "=", "rhs": 1})
    constraints.append({"name": "symmetry_break", "coefficients": {x[I[0], K[0]]: 1}, "sense": "=", "rhs": 1})
    for k in K:
        c = {x[i, k]: pop[i] for i in I}
        c[q[k]] = -1
        constraints.append({"name": f"population[{k}]", "coefficients": c, "sense": "=", "rhs": P})
    for k in K:
        for (i, j) in pairs:
            if i == j:
                c = {z[(i, j)]: 1, x[i, k]: -2}
            else:
                c = {z[(i, j)]: 1, x[i, k]: -1, x[j, k]: -1}
            constraints.append({"name": f"same_group[{k},{i},{j}]", "coefficients": c, "sense": ">=", "rhs": -1})
    return {"variables": variables, "objective": objective, "constraints": constraints}
