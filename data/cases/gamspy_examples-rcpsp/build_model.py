def build_model():
    job_rows = read_csv("data/jobs.csv")
    per_rows = read_csv("data/periods.csv")
    res_rows = read_csv("data/resources.csv")
    pred_rows = read_csv("data/precedences.csv")
    dem_rows = read_csv("data/demands.csv")

    J = [r["job"] for r in job_rows]
    dur = {r["job"]: int(r["duration"]) for r in job_rows}
    T = [r["period"] for r in per_rows]
    nT = len(T)
    ord_t = {t: k + 1 for k, t in enumerate(T)}
    R = [r["resource"] for r in res_rows]
    cap = {r["resource"]: float(r["capacity"]) for r in res_rows}
    pred = [(r["predecessor"], r["successor"]) for r in pred_rows]
    dem = {(r["job"], r["resource"]): float(r["demand"]) for r in dem_rows}

    preds = {j: [] for j in J}
    succs = {j: [] for j in J}
    for i, j in pred:
        preds[j].append(i)
        succs[i].append(j)

    eft = {J[0]: 1}
    for j in J[1:]:
        eft[j] = max([0] + [eft[i] + dur[j] for i in preds[j]])

    lft = {j: nT for j in J}
    for k in range(len(J) - 1, -1, -1):
        i = J[k]
        lft[i] = min([nT] + [lft[j] - dur[j] for j in succs[i]])

    tw_by_j = {j: [t for k, t in enumerate(T) if eft[j] <= k + 1 <= lft[j]] for j in J}
    x = {(j, t): f"x[{j},{t}]" for j in J for t in tw_by_j[j]}
    variables = [{"name": x[j, t], "type": "binary", "lb": 0, "ub": 1} for j in J for t in tw_by_j[j]]

    last_j = J[-1]
    actual = J[1:-1]
    obj = {x[last_j, t]: float(ord_t[t] - 1) for t in tw_by_j[last_j] if ord_t[t] - 1 != 0}

    constraints = []
    for j in J:
        constraints.append({
            "name": f"once[{j}]",
            "coefficients": {x[j, t]: 1.0 for t in tw_by_j[j]},
            "sense": "=",
            "rhs": 1.0,
        })

    for i, j in pred:
        co = {x[i, t]: float(ord_t[t]) for t in tw_by_j[i]}
        for t in tw_by_j[j]:
            co[x[j, t]] = co.get(x[j, t], 0.0) - float(ord_t[t])
        constraints.append({
            "name": f"precedence[{i},{j}]",
            "coefficients": co,
            "sense": "<=",
            "rhs": -float(dur[j]),
        })

    for r in R:
        for k, t in enumerate(T):
            co = {}
            for j in actual:
                d_jr = dem[j, r]
                if d_jr > 0 and dur[j] > 0:
                    hi = k + dur[j] if k + dur[j] < nT else nT
                    for tau_idx in range(k, hi):
                        tau = T[tau_idx]
                        if (j, tau) in x:
                            co[x[j, tau]] = d_jr
            if co:
                constraints.append({
                    "name": f"resusage[{r},{t}]",
                    "coefficients": co,
                    "sense": "<=",
                    "rhs": cap[r],
                })

    return {
        "variables": variables,
        "objective": {"sense": "min", "coefficients": obj, "constant": 0.0},
        "constraints": constraints,
    }
