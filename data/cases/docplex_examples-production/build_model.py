def build_model():
    prows = read_csv("data/products.csv")
    rrows = read_csv("data/resources.csv")
    crows = read_csv("data/consumptions.csv")
    P = [r["product"] for r in prows]
    R = [r["resource"] for r in rrows]
    dem = {r["product"]: float(r["demand"]) for r in prows}
    cin = {r["product"]: float(r["inside_cost"]) for r in prows}
    cout = {r["product"]: float(r["outside_cost"]) for r in prows}
    cap = {r["resource"]: float(r["capacity"]) for r in rrows}
    use = {(r["product"], r["resource"]): float(r["consumption"]) for r in crows}

    xin = {p: f"inside[{p}]" for p in P}
    xout = {p: f"outside[{p}]" for p in P}
    V = [{"name": xin[p], "type": "continuous", "lb": 0, "ub": None} for p in P]
    V += [{"name": xout[p], "type": "continuous", "lb": 0, "ub": None} for p in P]
    obj = {**{xin[p]: cin[p] for p in P}, **{xout[p]: cout[p] for p in P}}
    C = [{"name": f"demand[{p}]", "coefficients": {xin[p]: 1, xout[p]: 1}, "sense": ">=", "rhs": dem[p]} for p in P]
    for r in R:
        C.append({"name": f"res[{r}]", "coefficients": {xin[p]: use[p, r] for p in P if (p, r) in use}, "sense": "<=", "rhs": cap[r]})
    return {"variables": V, "objective": {"sense": "min", "coefficients": obj, "constant": 0}, "constraints": C}
