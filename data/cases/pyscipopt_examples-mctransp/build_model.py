def build_model():
    dem_rows = read_csv("data/demands.csv")
    fac_rows = read_csv("data/facilities.csv")
    com_rows = read_csv("data/commodities.csv")
    prod_rows = read_csv("data/facility_products.csv")
    cost_rows = read_csv("data/shipping_costs.csv")

    d = {(r["customer"], r["commodity"]): float(r["demand"]) for r in dem_rows}
    I = sorted({i for i, _ in d})
    K = sorted({k for _, k in d})
    J = [r["facility"] for r in fac_rows]
    M = {r["facility"]: float(r["capacity"]) for r in fac_rows}
    w = {r["commodity"]: float(r["weight"]) for r in com_rows}
    prod = [(r["facility"], r["commodity"]) for r in prod_rows]
    base_cost = {(r["customer"], r["facility"]): float(r["base_cost"]) for r in cost_rows}

    c = {(i, j, k): base_cost[i, j] * w[k] for i in I for j, k in prod}
    A = list(c)
    x = {t: f"x[{t[0]},{t[1]},{t[2]}]" for t in A}

    variables = [{"name": x[t], "type": "continuous", "lb": 0, "ub": None} for t in A]
    objective = {"sense": "min", "coefficients": {x[t]: c[t] for t in A}, "constant": 0}
    constraints = []
    for i in I:
        for k in K:
            constraints.append(
                {
                    "name": f"demand[{i},{k}]",
                    "coefficients": {x[i, j, k]: 1 for j in J if (i, j, k) in x},
                    "sense": "=",
                    "rhs": d[i, k],
                }
            )
    for j in J:
        constraints.append(
            {
                "name": f"capacity[{j}]",
                "coefficients": {x[i, j2, k]: 1 for i, j2, k in A if j2 == j},
                "sense": "<=",
                "rhs": M[j],
            }
        )
    return {"variables": variables, "objective": objective, "constraints": constraints}
