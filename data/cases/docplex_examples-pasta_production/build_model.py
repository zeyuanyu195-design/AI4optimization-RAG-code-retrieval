def build_model():
    prods = read_csv("data/products.csv")
    res = read_csv("data/resources.csv")
    cons = read_csv("data/consumptions.csv")

    P = [r["product"] for r in prods]
    R = [r["resource"] for r in res]
    dem = {r["product"]: float(r["demand"]) for r in prods}
    cin = {r["product"]: float(r["inside_cost"]) for r in prods}
    cout = {r["product"]: float(r["outside_cost"]) for r in prods}
    cap = {r["resource"]: float(r["capacity"]) for r in res}
    use = {(r["product"], r["resource"]): float(r["consumption"]) for r in cons}

    xin = {p: f"inside[{p}]" for p in P}
    xout = {p: f"outside[{p}]" for p in P}

    variables = [{"name": xin[p], "type": "continuous", "lb": 0, "ub": None} for p in P]
    variables.extend([{"name": xout[p], "type": "continuous", "lb": 0, "ub": None} for p in P])

    obj = {**{xin[p]: cin[p] for p in P}, **{xout[p]: cout[p] for p in P}}
    constraints = []
    for p in P:
        constraints.append({"name": f"demand[{p}]", "coefficients": {xin[p]: 1.0, xout[p]: 1.0}, "sense": ">=", "rhs": dem[p]})
    for r in R:
        constraints.append({"name": f"resource[{r}]", "coefficients": {xin[p]: use[p, r] for p in P}, "sense": "<=", "rhs": cap[r]})

    return {"variables": variables, "objective": {"sense": "min", "coefficients": obj, "constant": 0.0}, "constraints": constraints}
