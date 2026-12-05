def build_model():
    C = [r["customer"] for r in read_csv("data/customers.csv")]
    S = [r["site"] for r in read_csv("data/sites.csv")]
    cost = {(r["customer"], r["site"]): float(r["cost"]) for r in read_csv("data/satisfaction_costs.csv")}

    x = {s: f"SiteSelected[{s}]" for s in S}
    variables = [{"name": x[s], "type": "binary", "lb": 0, "ub": 1} for s in S]
    objective = {
        "sense": "min",
        "coefficients": {x[s]: sum(cost[(c, s)] for c in C) for s in S},
        "constant": 0,
    }
    constraints = [
        {
            "name": "EnforceSiteSelectedBinary",
            "coefficients": {x[s]: 1 for s in S},
            "sense": "=",
            "rhs": 1,
        }
    ]
    return {"variables": variables, "objective": objective, "constraints": constraints}
