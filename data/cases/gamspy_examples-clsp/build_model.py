def build_model():
    pr_rows = read_csv("data/products.csv")
    pe_rows = read_csv("data/periods.csv")
    re_rows = read_csv("data/resources.csv")
    kj_rows = read_csv("data/product_resources.csv")
    de_rows = read_csv("data/demands.csv")
    ca_rows = read_csv("data/capacities.csv")

    K = [r["product"] for r in pr_rows]
    T = [r["period"] for r in pe_rows]
    J = [r["resource"] for r in re_rows]
    s = {r["product"]: float(r["setup_cost"]) for r in pr_rows}
    h = {r["product"]: float(r["holding_cost"]) for r in pr_rows}
    KJ = {(r["product"], r["resource"]) for r in kj_rows}
    d = {(r["product"], r["period"]): float(r["demand"]) for r in de_rows}
    c = {(r["resource"], r["period"]): float(r["capacity"]) for r in ca_rows}
    tot_d = {k: sum(d[k, t] for t in T) for k in K}
    last_t = T[-1]

    X = {(k, t): f"X[{k},{t}]" for k in K for t in T}
    Y = {(k, t): f"Y[{k},{t}]" for k in K for t in T}
    Z = {(k, t): f"Z[{k},{t}]" for k in K for t in T}

    variables = [{"name": X[k, t], "type": "continuous", "lb": 0, "ub": None} for k in K for t in T]
    variables += [{"name": Y[k, t], "type": "binary", "lb": 0, "ub": 1} for k in K for t in T]
    variables += [{"name": Z[k, t], "type": "continuous", "lb": 0, "ub": 0 if t == last_t else None} for k in K for t in T]

    obj = {}
    for k in K:
        for t in T:
            obj[Y[k, t]] = s[k]
            obj[Z[k, t]] = h[k]

    constraints = []
    for k in K:
        for idx, t in enumerate(T):
            co = {Z[k, t]: 1.0, X[k, t]: -1.0}
            if idx > 0:
                co[Z[k, T[idx - 1]]] = -1.0
            constraints.append({"name": f"stock[{k},{t}]", "coefficients": co, "sense": "=", "rhs": -d[k, t]})
            constraints.append({"name": f"prod[{k},{t}]", "coefficients": {X[k, t]: 1.0, Y[k, t]: -tot_d[k]}, "sense": "<=", "rhs": 0.0})

    for j in J:
        for t in T:
            constraints.append({
                "name": f"cap[{j},{t}]",
                "coefficients": {X[k, t]: 1.0 for k in K if (k, j) in KJ},
                "sense": "<=",
                "rhs": c[j, t],
            })

    return {"variables": variables, "objective": {"sense": "min", "coefficients": obj, "constant": 0.0}, "constraints": constraints}
