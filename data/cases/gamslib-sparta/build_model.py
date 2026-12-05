def build_model():
    periods = read_csv("data/periods.csv")
    enlistments = read_csv("data/enlistments.csv")

    T = [r["year"] for r in periods]
    infl = {r["year"]: float(r["inflation_index"]) for r in periods}
    req = {r["year"]: float(r["troop_requirement"]) for r in periods}
    L = [r["enlistment"] for r in enlistments]
    dur = {r["enlistment"]: int(r["duration_years"]) for r in enlistments}
    clen = {r["enlistment"]: float(r["base_cost"]) for r in enlistments}

    x = {(t, l): f"x[{t},{l}]" for t in T for l in L}
    e = {t: f"e[{t}]" for t in T}

    variables = [{"name": x[t, l], "type": "continuous", "lb": 0.0, "ub": None} for t in T for l in L]
    variables.extend([{"name": e[t], "type": "continuous", "lb": req[t], "ub": None} for t in T])

    obj = {x[t, l]: infl[t] * clen[l] for t in T for l in L}
    constraints = []
    for h, t in enumerate(T):
        co = {e[t]: 1.0}
        if h > 0:
            co[e[T[h - 1]]] = -1.0
        for l in L:
            co[x[t, l]] = -1.0
            if h >= dur[l]:
                co[x[T[h - dur[l]], l]] = 1.0
        constraints.append({"name": f"bal4[{t}]", "coefficients": co, "sense": "=", "rhs": 0.0})

    return {"variables": variables, "objective": {"sense": "min", "coefficients": obj, "constant": 0.0}, "constraints": constraints}
