def build_model():
    qrows = read_csv("data/quarters.csv")
    lrows = read_csv("data/production_levels.csv")
    srows = read_csv("data/shifts.csv")
    par = {r["parameter"]: float(r["value"]) for r in read_csv("data/parameters.csv")}
    Q = [r["quarter"] for r in qrows]
    L = [r["level"] for r in lrows]
    S = [r["shift"] for r in srows]
    dem = {r["quarter"]: float(r["demand"]) for r in qrows}
    lc = {r["quarter"]: float(r["lease_cost"]) for r in qrows}
    ei = {r["quarter"]: float(r["initial_employment"]) for r in qrows}
    labor = {r["level"]: float(r["labor"]) for r in lrows}
    motors = {r["level"]: float(r["motors"]) for r in lrows}
    fixc = {r["shift"]: float(r["fixed_cost"]) for r in srows}
    labc = {r["shift"]: float(r["labor_cost"]) for r in srows}
    delt = {q: 1.0 / (1 + par["discount_rate"]) ** k for k, q in enumerate(Q)}
    invmax = sum(dem.values())
    pmax = len(S) * max(motors.values())
    pub = {r["quarter"]: (float(r["output_cap_fraction"]) * pmax if r["output_cap_fraction"].strip() != "" else None) for r in qrows}

    V = []
    obj = {}
    for q in Q:
        V.append({"name": f"p[{q}]", "type": "continuous", "lb": 0, "ub": pub[q]})
        V.append({"name": f"inv[{q}]", "type": "continuous", "lb": 0, "ub": None})
        V.append({"name": f"src[{q}]", "type": "continuous", "lb": 0, "ub": None})
        V.append({"name": f"e[{q}]", "type": "continuous", "lb": None, "ub": None})
        V.append({"name": f"h[{q}]", "type": "continuous", "lb": 0, "ub": None})
        V.append({"name": f"f[{q}]", "type": "continuous", "lb": 0, "ub": None})
        obj[f"p[{q}]"] = delt[q] * par["material_cost"] / 1000
        obj[f"src[{q}]"] = delt[q] / 1000
        obj[f"h[{q}]"] = delt[q] * par["hiring_cost"] / 1000
        obj[f"f[{q}]"] = delt[q] * par["firing_cost"] / 1000
        for s in S:
            V.append({"name": f"se[{q},{s}]", "type": "continuous", "lb": None, "ub": None})
            V.append({"name": f"shift[{q},{s}]", "type": "binary", "lb": 0, "ub": 1})
            obj[f"se[{q},{s}]"] = delt[q] * labc[s] / 1000
            obj[f"shift[{q},{s}]"] = delt[q] * fixc[s] / 1000
            for l in L:
                V.append({"name": f"ss[{l},{q},{s}]", "type": "continuous", "lb": 0, "ub": None})
                V.append({"name": f"ssb[{l},{q},{s}]", "type": "binary", "lb": 0, "ub": 1})
    V.append({"name": "lease", "type": "binary", "lb": 0, "ub": 1})
    obj["lease"] = sum(delt[q] * lc[q] for q in Q) / 1000

    C = []
    for k, q in enumerate(Q):
        c = {f"p[{q}]": 1}
        for s in S:
            for l in L:
                c[f"ss[{l},{q},{s}]"] = -motors[l]
        C.append({"name": f"sbp[{q}]", "coefficients": c, "sense": "=", "rhs": 0})
        c = {f"inv[{q}]": 1, f"p[{q}]": -1}
        if k > 0:
            c[f"inv[{Q[k - 1]}]"] = -1
        C.append({"name": f"invb[{q}]", "coefficients": c, "sense": "=", "rhs": -dem[q]})
        C.append({"name": f"dsrc[{q}]", "coefficients": {f"src[{q}]": 1, f"inv[{q}]": -par["space_rental"], "lease": par["space_rental"] * invmax}, "sense": ">=", "rhs": 0})
        c = {f"e[{q}]": 1}
        for s in S:
            c[f"se[{q},{s}]"] = -1
        C.append({"name": f"ed[{q}]", "coefficients": c, "sense": "=", "rhs": 0})
        c = {f"e[{q}]": 1, f"h[{q}]": -1, f"f[{q}]": 1}
        if k > 0:
            c[f"e[{Q[k - 1]}]"] = -1
        C.append({"name": f"eb1[{q}]", "coefficients": c, "sense": "=", "rhs": ei[q]})
        for s in S:
            c = {f"se[{q},{s}]": 1}
            for l in L:
                c[f"ss[{l},{q},{s}]"] = -labor[l]
            C.append({"name": f"sbse[{q},{s}]", "coefficients": c, "sense": "=", "rhs": 0})
            c = {f"ss[{l},{q},{s}]": 1 for l in L}
            c[f"shift[{q},{s}]"] = -1
            C.append({"name": f"scc[{q},{s}]", "coefficients": c, "sense": "=", "rhs": 0})
            C.append({"name": f"messb[{q},{s}]", "coefficients": {f"ssb[{l},{q},{s}]": 1 for l in L}, "sense": "=", "rhs": 1})
            for j, l in enumerate(L):
                c = {}
                for jj in range(max(0, j - 1), j + 1):
                    c[f"ss[{L[jj]},{q},{s}]"] = 1
                for jj in range(max(0, j - 2), j + 1):
                    c[f"ssb[{L[jj]},{q},{s}]"] = -1
                C.append({"name": f"lssb[{l},{q},{s}]", "coefficients": c, "sense": "<=", "rhs": 0})
    return {"variables": V, "objective": {"sense": "min", "coefficients": obj, "constant": 0}, "constraints": C}
