def build_model():
    G = [r["guest"].strip() for r in read_csv("data/guests.csv")]
    par = {r["parameter"]: int(float(r["value"])) for r in read_csv("data/parameters.csv")}
    mt, ms = par["max_tables"], par["max_table_size"]
    al = {c: i for i, c in enumerate("ABCDEFGHIJKLMNOPQRSTUVWXYZ")}
    tabs = [()]
    for g in G:
        tabs += [t + (g,) for t in tabs if len(t) < ms]
    T = tabs[1:]
    N = {t: f"x_{i}" for i, t in enumerate(T)}

    variables = [{"name": N[t], "type": "binary", "lb": 0, "ub": 1} for t in T]
    obj = {N[t]: abs(al[t[0]] - al[t[-1]]) for t in T}
    by_g = {g: {} for g in G}
    for t in T:
        nt = N[t]
        for g in t:
            by_g[g][nt] = 1
    constraints = [{"name": "max_tables", "coefficients": {N[t]: 1 for t in T}, "sense": "<=", "rhs": mt}]
    for g in G:
        constraints.append({"name": f"seat[{g}]", "coefficients": by_g[g], "sense": "=", "rhs": 1})
    return {"variables": variables, "objective": {"sense": "min", "coefficients": obj, "constant": 0}, "constraints": constraints}
