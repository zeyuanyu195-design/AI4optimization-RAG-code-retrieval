def build_model():
    data = read_json("data/instance.json")
    NI, NK, NT = int(data["parameters"]["NI"]), int(data["parameters"]["NK"]), int(data["parameters"]["NT"])
    I, K, T = list(range(NI)), list(range(NK)), list(range(NT))

    f = float(data["costs"]["setup_cost_f"])
    g = float(data["costs"]["startup_cost_g"])
    h = [float(v) for v in data["costs"]["holding_cost_h"]]
    e = [float(v) for v in data["costs"]["backlogging_cost_e"]]
    C = [float(v) for v in data["machine_data"]["capacity_C"]]
    sig = [float(v) for v in data["machine_data"]["startup_time_sigma"]]
    d = [[float(v) for v in row] for row in data["demand"]]
    s0 = [float(v) for v in data["initial_conditions"]["initial_stock_s0"]]
    r0 = [float(v) for v in data["initial_conditions"]["initial_backlog_r0"]]

    x = {(i, k, t): f"x[{i},{k},{t}]" for i in I for k in K for t in T}
    s = {(i, t): f"s[{i},{t}]" for i in I for t in T}
    r = {(i, t): f"r[{i},{t}]" for i in I for t in T}
    y = {(i, k, t): f"y[{i},{k},{t}]" for i in I for k in K for t in T}
    z = {(i, k, t): f"z[{i},{k},{t}]" for i in I for k in K for t in T}

    variables = [{"name": nm, "type": "continuous", "lb": 0, "ub": None} for nm in list(x.values()) + list(s.values()) + list(r.values())]
    variables += [{"name": nm, "type": "binary", "lb": 0, "ub": 1} for nm in list(y.values()) + list(z.values())]

    obj = {}
    for i in I:
        for t in T:
            obj[s[i, t]] = h[i]
            obj[r[i, t]] = e[i]
            for k in K:
                obj[y[i, k, t]] = f
                obj[z[i, k, t]] = g

    rows = []
    for i in I:
        for t in T:
            co = {x[i, k, t]: 1.0 for k in K}
            co[s[i, t]] = -1.0
            co[r[i, t]] = 1.0
            rhs = d[i][t]
            if t == 0:
                rhs += -s0[i] + r0[i]
            else:
                co[s[i, t - 1]] = 1.0
                co[r[i, t - 1]] = -1.0
            rows.append((co, "=", rhs))
    for i in I:
        for k in K:
            for t in T:
                rows.append(({x[i, k, t]: 1.0, z[i, k, t]: sig[k], y[i, k, t]: -C[k]}, "<=", 0.0))
                co_st = {z[i, k, t]: 1.0, y[i, k, t]: -1.0}
                if t > 0:
                    co_st[y[i, k, t - 1]] = 1.0
                rows.append((co_st, ">=", 0.0))
                rows.append(({z[i, k, t]: 1.0, y[i, k, t]: -1.0}, "<=", 0.0))
                co_lk = {z[i, k, t]: 1.0}
                if t > 0:
                    co_lk[y[i, k, t - 1]] = 1.0
                for j in I:
                    if j != i:
                        co_lk[y[j, k, t]] = 1.0
                        co_lk[z[j, k, t]] = -1.0
                rows.append((co_lk, "<=", 1.0))
    for k in K:
        for t in T:
            rows.append(({y[i, k, t]: 1.0 for i in I}, "<=", 1.0))

    constraints = [{"name": f"c{m}", "coefficients": co, "sense": sn, "rhs": b} for m, (co, sn, b) in enumerate(rows)]
    return {"variables": variables, "objective": {"sense": "min", "coefficients": obj, "constant": 0.0}, "constraints": constraints}
