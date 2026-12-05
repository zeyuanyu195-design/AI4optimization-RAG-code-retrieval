def build_model():
    S = [r["site"] for r in read_csv("data/sites.csv")]
    reg_rows = read_csv("data/regions.csv")
    R = [r["region"] for r in reg_rows]
    req = {r["region"]: float(r["min_centres"]) for r in reg_rows}
    cov = {(r["region"], r["site"]) for r in read_csv("data/coverage.csv")}

    x = {s: f"x[{s}]" for s in S}
    variables = [{"name": x[s], "type": "binary", "lb": 0, "ub": 1} for s in S]
    objective = {"sense": "min", "coefficients": {x[s]: 1.0 for s in S}, "constant": 0.0}

    constraints = []
    for r in R:
        constraints.append({
            "name": f"cover[{r}]",
            "coefficients": {x[s]: 1.0 for s in S if (r, s) in cov},
            "sense": ">=",
            "rhs": req[r],
        })

    return {"variables": variables, "objective": objective, "constraints": constraints}
