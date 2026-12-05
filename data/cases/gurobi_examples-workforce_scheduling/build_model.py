def build_model():
    sh_rows = read_csv("data/shifts.csv")
    wk_rows = read_csv("data/workers.csv")
    av_rows = read_csv("data/availability.csv")
    par = {r["parameter"]: float(r["value"]) for r in read_csv("data/parameters.csv")}
    rel_tol = par["rel_tol"]

    S = [r["shift"] for r in sh_rows]
    req = {r["shift"]: float(r["requirement"]) for r in sh_rows}
    W = [r["worker"] for r in wk_rows]
    A = [(r["worker"], r["shift"]) for r in av_rows]

    av_by_s = {s: [] for s in S}
    av_by_w = {w: [] for w in W}
    for w, s in A:
        av_by_s[s].append(w)
        av_by_w[w].append(s)

    opt_slack = sum(max(0.0, req[s] - len(av_by_s[s])) for s in S)

    x = {(w, s): f"x[{w},{s}]" for w, s in A}
    sl = {s: f"Slack[{s}]" for s in S}
    ts = {w: f"TotShifts[{w}]" for w in W}

    V = [{"name": x[w, s], "type": "binary", "lb": 0, "ub": 1} for w, s in A]
    V += [{"name": sl[s], "type": "continuous", "lb": 0.0, "ub": None} for s in S]
    V.append({"name": "totSlack", "type": "continuous", "lb": 0.0, "ub": None})
    V += [{"name": ts[w], "type": "continuous", "lb": 0.0, "ub": None} for w in W]
    V.append({"name": "minShift", "type": "continuous", "lb": 0.0, "ub": None})
    V.append({"name": "maxShift", "type": "continuous", "lb": 0.0, "ub": None})

    obj = {"maxShift": 1.0, "minShift": -1.0}

    cons = []
    for s in S:
        co = {x[w, s]: 1.0 for w in av_by_s[s]}
        co[sl[s]] = 1.0
        cons.append({"name": f"shiftRequirement[{s}]", "coefficients": co, "sense": "=", "rhs": req[s]})

    co_tot = {sl[s]: -1.0 for s in S}
    co_tot["totSlack"] = 1.0
    cons.append({"name": "totSlack_def", "coefficients": co_tot, "sense": "=", "rhs": 0.0})
    cons.append({"name": "totSlack_tol", "coefficients": {"totSlack": 1.0}, "sense": "<=", "rhs": (1.0 + rel_tol) * opt_slack})

    for w in W:
        co_w = {x[w, s]: -1.0 for s in av_by_w[w]}
        co_w[ts[w]] = 1.0
        cons.append({"name": f"totShifts[{w}]", "coefficients": co_w, "sense": "=", "rhs": 0.0})
        cons.append({"name": f"minShift_ub[{w}]", "coefficients": {"minShift": 1.0, ts[w]: -1.0}, "sense": "<=", "rhs": 0.0})
        cons.append({"name": f"maxShift_lb[{w}]", "coefficients": {"maxShift": 1.0, ts[w]: -1.0}, "sense": ">=", "rhs": 0.0})

    return {"variables": V, "objective": {"sense": "min", "coefficients": obj, "constant": 0.0}, "constraints": cons}
