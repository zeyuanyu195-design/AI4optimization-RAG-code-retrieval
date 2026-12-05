def build_model():
    offers = read_csv("data/customer_offers.csv")
    quotas = read_csv("data/cluster_quotas.csv")
    params = {r["parameter"]: float(r["value"]) for r in read_csv("data/parameters.csv")}
    budget_cap = params["initial_budget"] + params["budget_correction"]

    C = []
    profit = {}
    cost = {}
    cust_pairs = []
    seen_ki = {}
    for r in offers:
        k, i, j = r["cluster"], r["customer"], r["product"]
        C.append((k, i, j))
        profit[(k, i, j)] = float(r["expected_profit"])
        cost[(k, i, j)] = float(r["offering_cost"])
        if (k, i) not in seen_ki:
            seen_ki[(k, i)] = 1
            cust_pairs.append((k, i))

    x = {(k, i, j): f"assign[{k},{i},{j}]" for (k, i, j) in C}
    variables = [{"name": x[t], "type": "binary", "lb": 0, "ub": 1} for t in C]
    objective = {"sense": "max", "coefficients": {x[t]: profit[t] for t in C}, "constant": 0}

    constraints = []
    for r in quotas:
        k, j, y_kj = r["cluster"], r["product"], int(float(r["target_offers"]))
        constraints.append({
            "name": f"prodOffers[{k},{j}]",
            "coefficients": {x[(kk, i, jj)]: 1 for (kk, i, jj) in C if kk == k and jj == j},
            "sense": "=",
            "rhs": y_kj,
        })
    for (k, i) in cust_pairs:
        constraints.append({
            "name": f"custOffers[{k},{i}]",
            "coefficients": {x[(kk, ii, j)]: 1 for (kk, ii, j) in C if kk == k and ii == i},
            "sense": "<=",
            "rhs": 1,
        })
    constraints.append({
        "name": "total_budget",
        "coefficients": {x[t]: cost[t] for t in C},
        "sense": "<=",
        "rhs": budget_cap,
    })
    return {"variables": variables, "objective": objective, "constraints": constraints}
