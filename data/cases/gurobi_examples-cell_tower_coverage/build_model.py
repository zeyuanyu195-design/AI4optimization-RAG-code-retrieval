def build_model():
    regions = read_csv("data/regions.csv")
    sites = read_csv("data/sites.csv")
    cover_rows = read_csv("data/coverage.csv")
    params = {r["parameter"]: float(r["value"]) for r in read_csv("data/parameters.csv")}
    budget = params["budget"]
    R = [r["region"] for r in regions]
    S = [r["site"] for r in sites]
    pop = {r["region"]: float(r["population"]) for r in regions}
    cost = {r["site"]: float(r["build_cost"]) for r in sites}
    covers = {j: [] for j in R}
    for r in cover_rows:
        covers[r["region"]].append(r["site"])

    variables = [{"name": f"build[{i}]", "type": "binary", "lb": 0, "ub": 1} for i in S]
    variables += [{"name": f"covered[{j}]", "type": "binary", "lb": 0, "ub": 1} for j in R]
    objective = {"sense": "max", "coefficients": {f"covered[{j}]": pop[j] for j in R}, "constant": 0}
    constraints = []
    for j in R:
        coef = {f"build[{i}]": 1 for i in covers[j]}
        coef[f"covered[{j}]"] = -1
        constraints.append({"name": f"cover[{j}]", "coefficients": coef, "sense": ">=", "rhs": 0})
    constraints.append({"name": "budget", "coefficients": {f"build[{i}]": cost[i] for i in S}, "sense": "<=", "rhs": budget})
    return {"variables": variables, "objective": objective, "constraints": constraints}
