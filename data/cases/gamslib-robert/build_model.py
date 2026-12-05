def build_model():
    periods = read_csv("data/periods.csv")
    products = read_csv("data/products.csv")
    materials = read_csv("data/raw_materials.csv")
    io_rows = read_csv("data/input_coefficients.csv")
    profit_rows = read_csv("data/profits.csv")
    params = {r["parameter"]: float(r["value"]) for r in read_csv("data/parameters.csv")}

    P = [r["product"] for r in products]
    R = [r["material"] for r in materials]
    TT = [r["period"] for r in periods]
    T = [r["period"] for r in periods if r["is_active"] == "1"]
    t_first, t_end = TT[0], TT[-1]

    max_stock = {r["material"]: float(r["max_initial_stock"]) for r in materials}
    store_cost = {r["material"]: float(r["storage_cost"]) for r in materials}
    res_val = {r["material"]: float(r["residual_value"]) for r in materials}
    a = {(r["material"], r["product"]): float(r["coefficient"]) for r in io_rows}
    c = {(r["product"], r["period"]): float(r["unit_profit"]) for r in profit_rows}
    m = params["max_production"]

    x = {(p, t): f"x[{p},{t}]" for p in P for t in T}
    s = {(r, t): f"s[{r},{t}]" for r in R for t in TT}

    variables = [{"name": x[p, t], "type": "continuous", "lb": 0, "ub": None} for p in P for t in T]
    variables += [{"name": s[r, t], "type": "continuous", "lb": 0, "ub": max_stock[r] if t == t_first else None} for r in R for t in TT]

    obj = {x[p, t]: c[p, t] for p in P for t in T}
    for r in R:
        for t in T:
            obj[s[r, t]] = -store_cost[r]
        obj[s[r, t_end]] = res_val[r]

    constraints = []
    for t in T:
        constraints.append({"name": f"cc[{t}]", "coefficients": {x[p, t]: 1.0 for p in P}, "sense": "<=", "rhs": m})
    for t_cur, t_nxt in zip(TT[:-1], TT[1:]):
        for r in R:
            coef = {x[p, t_cur]: a[r, p] for p in P}
            coef[s[r, t_cur]] = -1.0
            coef[s[r, t_nxt]] = 1.0
            constraints.append({"name": f"sb[{r},{t_nxt}]", "coefficients": coef, "sense": "=", "rhs": 0.0})

    return {"variables": variables, "objective": {"sense": "max", "coefficients": obj, "constant": 0.0}, "constraints": constraints}
