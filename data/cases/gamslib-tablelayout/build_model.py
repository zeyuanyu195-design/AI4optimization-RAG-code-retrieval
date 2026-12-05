def build_model():
    cfg_rows = read_csv("data/configurations.csv")
    params = {r["parameter"]: float(r["value"]) for r in read_csv("data/parameters.csv")}
    pw = params["page_width"]

    rcwh = []
    seen = {}
    for rec in cfg_rows:
        key = (rec["row"], rec["col"], rec["width"], rec["height"])
        if key not in seen:
            seen[key] = 1
            rcwh.append(key)

    R = sorted({r for r, _, _, _ in rcwh}, key=int)
    C = sorted({c for _, c, _, _ in rcwh}, key=int)
    nw = {w: float(w) for _, _, w, _ in rcwh}
    nh = {h: float(h) for _, _, _, h in rcwh}

    rh_cand = {r: [] for r in R}
    for r, _, _, h in rcwh:
        rh_cand[r].append(h)

    RH = []
    min_w = {}
    for r in R:
        for h in sorted(set(rh_cand[r]), key=int):
            ok = True
            for c in C:
                fits = [nw[w] for rr, cc, w, hh in rcwh if rr == r and cc == c and nh[hh] <= nh[h]]
                if not fits:
                    ok = False
                else:
                    min_w[r, c, h] = min(fits)
            if ok:
                RH.append((r, h))

    bRH = {(r, h): f"bRH[{r},{h}]" for r, h in RH}
    xRCw = {(r, c): f"xRCw[{r},{c}]" for r in R for c in C}
    xCw = {c: f"xCw[{c}]" for c in C}

    variables = [{"name": bRH[r, h], "type": "binary", "lb": 0, "ub": 1} for r, h in RH]
    variables += [{"name": xRCw[r, c], "type": "continuous", "lb": None, "ub": None} for r in R for c in C]
    variables += [{"name": xCw[c], "type": "continuous", "lb": None, "ub": None} for c in C]

    obj = {bRH[r, h]: nh[h] for r, h in RH}
    constraints = []
    for r in R:
        constraints.append({"name": f"defbRH[{r}]", "coefficients": {bRH[rr, h]: 1.0 for rr, h in RH if rr == r}, "sense": "=", "rhs": 1.0})
    for r in R:
        for c in C:
            coef = {bRH[rr, h]: -min_w[r, c, h] for rr, h in RH if rr == r}
            coef[xRCw[r, c]] = 1.0
            constraints.append({"name": f"defxRCw[{r},{c}]", "coefficients": coef, "sense": "=", "rhs": 0.0})
            constraints.append({"name": f"defxCwMIP[{r},{c}]", "coefficients": {xCw[c]: 1.0, xRCw[r, c]: -1.0}, "sense": ">=", "rhs": 0.0})
    constraints.append({"name": "defpw", "coefficients": {xCw[c]: 1.0 for c in C}, "sense": "<=", "rhs": pw})

    return {"variables": variables, "objective": {"sense": "min", "coefficients": obj, "constant": 0.0}, "constraints": constraints}
