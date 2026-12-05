def build_model():
    cov_rows = read_csv("data/covariates.csv")
    resp_rows = read_csv("data/responses.csv")
    feat_rows = read_csv("data/features.csv")
    par = {r["parameter"]: float(r["value"]) for r in read_csv("data/parameters.csv")}
    delta, b0 = par["delta"], par["unit_beta"]

    P = [r["covariate"] for r in cov_rows]
    is_fix = {r["covariate"]: r["is_normalized_unit"] == "1" for r in cov_rows}
    T = [r["household"] for r in resp_rows]
    N = len(T)
    y = {r["household"]: float(r["choice"]) for r in resp_rows}
    X = {(r["household"], r["covariate"]): float(r["value"]) for r in feat_rows}

    mean = {p: sum(X[t, p] for t in T) / N for p in P}
    stdev = {p: (sum((X[t, p] - mean[p]) ** 2 for t in T) / (N - 1)) ** 0.5 for p in P}
    Xnms = {(t, p): (X[t, p] - mean[p]) / stdev[p] if stdev[p] > 0 else 1.0 for t in T for p in P}
    omega = {
        t: sum((b0 if is_fix[p] else delta) * abs(Xnms[t, p]) for p in P)
        for t in T
    }

    z = {t: f"z[{t}]" for t in T}
    beta = {p: f"beta[{p}]" for p in P}

    variables = [{"name": z[t], "type": "binary", "lb": 0, "ub": 1} for t in T]
    for p in P:
        if is_fix[p]:
            variables.append({"name": beta[p], "type": "continuous", "lb": b0, "ub": b0})
        else:
            variables.append({"name": beta[p], "type": "continuous", "lb": -delta, "ub": delta})

    objective = {"sense": "max", "coefficients": {z[t]: 1.0 for t in T}, "constant": 0}

    constraints = []
    for t in T:
        sgn = 1.0 - 2.0 * y[t]
        coeffs = {beta[p]: sgn * Xnms[t, p] for p in P}
        coeffs[z[t]] = omega[t]
        constraints.append({"name": f"cosg[{t}]", "coefficients": coeffs, "sense": "<=", "rhs": omega[t]})

    return {"variables": variables, "objective": objective, "constraints": constraints}
