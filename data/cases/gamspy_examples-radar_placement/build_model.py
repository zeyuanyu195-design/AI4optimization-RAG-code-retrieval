def build_model():
    airports = read_csv("data/airports.csv")
    pops = read_csv("data/population_centers.csv")
    links = read_csv("data/coverage_links.csv")
    params = {r["parameter"]: float(r["value"]) for r in read_csv("data/parameters.csv")}
    num_radars = params["num_radars"]

    J = [r["id"] for r in airports]
    I = [r["id"] for r in pops]
    pop = {r["id"]: float(r["population"]) for r in pops}

    L = []
    qual = {}
    by_pop = {i: [] for i in I}
    for r in links:
        j, i, q = r["airport"], r["pop_point"], float(r["quality"])
        L.append((j, i))
        qual[j, i] = q
        by_pop[i].append(j)

    x = {j: f"x[{j}]" for j in J}
    z = {(j, i): f"z[{j},{i}]" for j, i in L}

    variables = (
        [{"name": x[j], "type": "binary", "lb": 0, "ub": 1} for j in J]
        + [{"name": z[j, i], "type": "binary", "lb": 0, "ub": 1} for j, i in L]
    )
    obj = {z[j, i]: pop[i] * qual[j, i] for j, i in L}

    constraints = [
        {"name": "radar_limit", "coefficients": {x[j]: 1.0 for j in J}, "sense": "=", "rhs": num_radars}
    ]
    for i in I:
        if by_pop[i]:
            constraints.append({
                "name": f"single_source[{i}]",
                "coefficients": {z[j, i]: 1.0 for j in by_pop[i]},
                "sense": "<=",
                "rhs": 1.0,
            })
    for j, i in L:
        constraints.append({
            "name": f"linkage[{j},{i}]",
            "coefficients": {z[j, i]: 1.0, x[j]: -1.0},
            "sense": "<=",
            "rhs": 0.0,
        })

    return {
        "variables": variables,
        "objective": {"sense": "max", "coefficients": obj, "constant": 0},
        "constraints": constraints,
    }
