def build_model():
    d = read_json("data/instance.json")
    nf, nc = int(d["num_facilities"]), int(d["num_customers"])
    fc, cd = d["facility_cost"], d["customer_demands"]
    cf = d["customer_to_facilities_coverage"]
    ptype = d["problem_types"][0]
    y = [f"y_{i}" for i in range(nf)]
    z = [f"z_{j}" for j in range(nc)]
    V = [{"name": y[i], "type": "binary", "lb": 0, "ub": 1} for i in range(nf)]
    V += [{"name": z[j], "type": "continuous", "lb": 0, "ub": 1} for j in range(nc)]
    rows = []
    for j in range(nc):
        co = {y[int(i)]: 1.0 for i in set(cf.get(str(j), []))}
        co[z[j]] = -1.0
        rows.append((co, ">=", 0.0))
    if ptype == "PSCLP":
        rows.append(({z[j]: float(cd[j]) for j in range(nc)}, ">=", float(d["covering_demand_D"])))
        obj = {"sense": "min", "coefficients": {y[i]: float(fc[i]) for i in range(nf)}, "constant": 0.0}
    else:
        rows.append(({y[i]: float(fc[i]) for i in range(nf)}, "<=", float(d["budget_B"])))
        obj = {"sense": "max", "coefficients": {z[j]: float(cd[j]) for j in range(nc)}, "constant": 0.0}
    return {
        "variables": V,
        "objective": obj,
        "constraints": [{"name": f"c{k}", "coefficients": co, "sense": s, "rhs": b} for k, (co, s, b) in enumerate(rows)],
    }
