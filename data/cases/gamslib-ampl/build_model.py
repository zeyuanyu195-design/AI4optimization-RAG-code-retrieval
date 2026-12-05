def build_model():
    prod_rows = read_csv("data/products.csv")
    raw_rows = read_csv("data/raw_materials.csv")
    per_rows = read_csv("data/periods.csv")
    inp_rows = read_csv("data/material_inputs.csv")
    prof_rows = read_csv("data/unit_profits.csv")
    params = {r["parameter"]: float(r["value"]) for r in read_csv("data/parameters.csv")}

    P = [r["product"] for r in prod_rows]
    R = [r["raw_material"] for r in raw_rows]
    TL = [r["period"] for r in per_rows]
    T = [r["period"] for r in per_rows if r["is_production_period"] == "1"]

    b = {r["raw_material"]: float(r["initial_stock"]) for r in raw_rows}
    d = {r["raw_material"]: float(r["storage_cost"]) for r in raw_rows}
    f = {r["raw_material"]: float(r["residual_value"]) for r in raw_rows}
    a = {(r["raw_material"], r["product"]): float(r["input_per_unit"]) for r in inp_rows}
    c = {(r["product"], r["period"]): float(r["unit_profit"]) for r in prof_rows}
    m = params["max_production"]

    t_first = TL[0]
    t_last = TL[-1]

    x = {(p, t): f"x[{p},{t}]" for p in P for t in T}
    s = {(r, tau): f"s[{r},{tau}]" for r in R for tau in TL}

    variables = [{"name": x[p, t], "type": "continuous", "lb": 0, "ub": None} for p in P for t in T]
    for r in R:
        for tau in TL:
            ub = b[r] if tau == t_first else None
            variables.append({"name": s[r, tau], "type": "continuous", "lb": 0, "ub": ub})

    obj_coeffs = {x[p, t]: c[p, t] for p in P for t in T}
    for r in R:
        for t in T:
            obj_coeffs[s[r, t]] = -d[r]
        obj_coeffs[s[r, t_last]] = f[r]

    objective = {"sense": "max", "coefficients": obj_coeffs, "constant": 0}

    constraints = []
    for t in T:
        constraints.append({
            "name": f"limit[{t}]",
            "coefficients": {x[p, t]: 1.0 for p in P},
            "sense": "<=",
            "rhs": m,
        })
    for r in R:
        for t, next_t in zip(TL[:-1], TL[1:]):
            coeffs = {x[p, t]: a[r, p] for p in P}
            coeffs[s[r, t]] = -1.0
            coeffs[s[r, next_t]] = 1.0
            constraints.append({
                "name": f"balance[{r},{next_t}]",
                "coefficients": coeffs,
                "sense": "=",
                "rhs": 0.0,
            })

    return {"variables": variables, "objective": objective, "constraints": constraints}
