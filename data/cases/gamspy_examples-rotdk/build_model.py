def build_model():
    sc, pe, cm, di_rows, pa = [read_csv_rows(f"data/{f}.csv")[1:] for f in ("scenarios", "periods", "components", "demand_increments", "parameters")]
    S = [s for (s,) in sc]
    T = [t for (t,) in pe]
    J, c, p = [], {}, {}
    for j, cs, cp in cm:
        J.append(j)
        c[j], p[j] = float(cs), float(cp)
    par = {k: float(v) for k, v in pa}
    di = {(s, t): float(v) for s, t, v in di_rows}
    dis = {t: par["discount_base"] ** k for k, t in enumerate(T)}
    w_prob = par["shortage_penalty"] / len(S)

    x = {(j, t): f"x[{j},{t}]" for j in J for t in T}
    z = {s: f"z[{s}]" for s in S}
    cap = {t: f"cap[{t}]" for t in T}

    variables = [{"name": x[j, t], "type": "integer", "lb": 0.0, "ub": None} for j in J for t in T]
    variables.extend([{"name": z[s], "type": "continuous", "lb": 0.0, "ub": None} for s in S])
    variables.extend([{"name": cap[t], "type": "continuous", "lb": None, "ub": None} for t in T])

    obj = {x[j, t]: dis[t] * p[j] for j in J for t in T}
    for s in S:
        obj[z[s]] = w_prob

    constraints = []
    for k, t in enumerate(T):
        co = {x[j, t]: -c[j] for j in J}
        co[cap[t]] = 1.0
        if k > 0:
            co[cap[T[k - 1]]] = -1.0
        constraints.append({"name": f"capbal[{t}]", "coefficients": co, "sense": "=", "rhs": 0.0})

    for s in S:
        acc = 0.0
        for t in T:
            acc += di.get((s, t), 0.0)
            constraints.append({
                "name": f"dembal[{t},{s}]",
                "coefficients": {cap[t]: 1.0, z[s]: 1.0},
                "sense": ">=",
                "rhs": acc,
            })

    return {
        "variables": variables,
        "objective": {"sense": "min", "coefficients": obj, "constant": 0.0},
        "constraints": constraints,
    }
