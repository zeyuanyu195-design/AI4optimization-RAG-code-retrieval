def build_model():
    R = [r["resource"] for r in read_csv("data/resources.csv")]
    J = [r["job"] for r in read_csv("data/jobs.csv")]
    comb = read_csv("data/combinations.csv")
    par = {r["parameter"]: float(r["value"]) for r in read_csv("data/parameters.csv")}
    B = par["budget"]
    M = par["unfilled_job_penalty"]

    pairs = []
    ms = {}
    cost = {}
    for r in comb:
        k = (r["resource"], r["job"])
        pairs.append(k)
        ms[k] = float(r["matching_score"])
        cost[k] = float(r["cost"])

    x = {k: f"assign[{k[0]},{k[1]}]" for k in pairs}
    g = {j: f"gap[{j}]" for j in J}

    V = [{"name": x[k], "type": "binary", "lb": 0, "ub": 1} for k in pairs]
    V += [{"name": g[j], "type": "continuous", "lb": 0, "ub": None} for j in J]

    obj = {x[k]: ms[k] for k in pairs}
    for j in J:
        obj[g[j]] = -M

    cons = []
    for j in J:
        co = {x[r, j]: 1.0 for r in R if (r, j) in x}
        co[g[j]] = 1.0
        cons.append({"name": f"job[{j}]", "coefficients": co, "sense": "=", "rhs": 1.0})
    for r in R:
        co = {x[r, j]: 1.0 for j in J if (r, j) in x}
        cons.append({"name": f"resource[{r}]", "coefficients": co, "sense": "<=", "rhs": 1.0})
    cons.append({
        "name": "budget",
        "coefficients": {x[k]: cost[k] for k in pairs},
        "sense": "<=",
        "rhs": B,
    })

    return {"variables": V, "objective": {"sense": "max", "coefficients": obj, "constant": 0.0}, "constraints": cons}
