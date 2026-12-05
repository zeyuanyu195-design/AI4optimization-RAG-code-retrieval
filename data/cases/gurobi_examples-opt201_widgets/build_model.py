def build_model():
    fac_rows = read_csv("data/facilities.csv")
    hub_rows = read_csv("data/hubs.csv")
    cost_rows = read_csv("data/cost.csv")
    par = {r["parameter"]: float(r["value"]) for r in read_csv("data/parameters.csv")}

    frac = par["min_prod_fraction"]
    c_min = par["min_shipment"]

    P = [r["production"] for r in fac_rows]
    m_p = {r["production"]: float(r["max_production"]) for r in fac_rows}
    D = [r["distribution"] for r in hub_rows]
    n_d = {r["distribution"]: float(r["demand"]) for r in hub_rows}
    tc = {(r["production"], r["distribution"]): float(r["cost"]) for r in cost_rows}

    x = {(p, d): f"prod_ship[{p},{d}]" for p in P for d in D}
    z = {(p, d): f"min_distribution[{p},{d}]" for p in P for d in D}

    V = [{"name": x[p, d], "type": "continuous", "lb": 0.0, "ub": None} for p in P for d in D]
    V += [{"name": z[p, d], "type": "binary", "lb": 0, "ub": 1} for p in P for d in D]

    obj = {x[p, d]: tc[p, d] for p in P for d in D}

    cons = []
    for p in P:
        row = {x[p, d]: 1.0 for d in D}
        cons.append({"name": f"can_produce[{p}]", "coefficients": row, "sense": "<=", "rhs": m_p[p]})
        cons.append({"name": f"must_produce[{p}]", "coefficients": row.copy(), "sense": ">=", "rhs": frac * m_p[p]})
    for d in D:
        cons.append({"name": f"meet_demand[{d}]", "coefficients": {x[p, d]: 1.0 for p in P}, "sense": ">=", "rhs": n_d[d]})
    for p in P:
        for d in D:
            cons.append({"name": f"min_ship1[{p},{d}]", "coefficients": {x[p, d]: 1.0, z[p, d]: m_p[p]}, "sense": "<=", "rhs": m_p[p]})
            cons.append({"name": f"min_ship2[{p},{d}]", "coefficients": {x[p, d]: 1.0, z[p, d]: c_min}, "sense": ">=", "rhs": c_min})

    return {"variables": V, "objective": {"sense": "min", "coefficients": obj, "constant": 0.0}, "constraints": cons}
