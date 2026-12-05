def build_model():
    d = read_json("data/instance.json")
    par = d["parameters"]
    m, n, T = int(par["num_facilities"]), int(par["num_customers"]), int(par["num_periods"])
    sig = [float(v) for v in d["seasonal_factors"]]
    dem = [float(v) for v in d["demands"]]
    cap, hc, tc = d["capacities"], d["holding_costs"], d["transportation_costs"]
    x = {(i, j): f"x_{i}_{j}" for i in range(m) for j in range(n)}
    Iv = {(i, t): f"I_{i}_{t}" for i in range(m) for t in range(T)}
    V = [{"name": nm, "type": "binary", "lb": 0, "ub": 1} for nm in x.values()]
    V += [{"name": nm, "type": "continuous", "lb": 0, "ub": None} for nm in Iv.values()]
    obj = {**{x[i, j]: sum(float(tc[i][j][t]) for t in range(T)) for i, j in x}, **{Iv[i, t]: float(hc[i][t]) for i, t in Iv}}
    rows = []
    for i in range(m):
        for t in range(T):
            co = {**{x[i, j]: sig[t] * dem[j] for j in range(n)}, Iv[i, t]: 1.0}
            if t > 0:
                co[Iv[i, t - 1]] = -1.0
            rows.append((co, "<=", float(cap[i][t])))
    for j in range(n):
        rows.append(({x[i, j]: 1.0 for i in range(m)}, "=", 1.0))
    return {
        "variables": V,
        "objective": {"sense": "min", "coefficients": obj, "constant": 0.0},
        "constraints": [{"name": f"c{k}", "coefficients": co, "sense": s, "rhs": b} for k, (co, s, b) in enumerate(rows)],
    }
