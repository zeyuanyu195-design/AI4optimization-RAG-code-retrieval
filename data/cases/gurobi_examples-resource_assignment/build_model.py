def build_model():
    rt_rows = read_csv("data/routes.csv")
    or_rows = read_csv("data/orders.csv")
    p = {r["parameter"]: float(r["value"]) for r in read_csv("data/parameters.csv")}
    t_lo = p["earliest_time"]
    t_hi = p["latest_time"]
    K = int(p["resource_limit"])
    W = p["order_coverage_weight"]

    R = [int(r["Route ID"]) for r in rt_rows]
    bE = {int(r["Route ID"]): float(r["Earliest Start Time"]) for r in rt_rows}
    bL = {int(r["Route ID"]): float(r["Latest Start Time"]) for r in rt_rows}
    fE = {int(r["Route ID"]): float(r["Earliest End Time"]) for r in rt_rows}
    fL = {int(r["Route ID"]): float(r["Latest End Time"]) for r in rt_rows}
    dur = {int(r["Route ID"]): float(r["Total Time"]) for r in rt_rows}

    O = []
    ord_rt = {}
    for r in or_rows:
        o = r["Customer Name"]
        if o not in ord_rt:
            O.append(o)
        ord_rt[o] = int(r["Route ID"])

    V_set = list(range(K))
    P = [(r, h) for r in R for h in R if r != h]

    V = [{"name": f"u[{o}]", "type": "binary", "lb": 0, "ub": 1} for o in O]
    V += [{"name": f"x[{r}]", "type": "binary", "lb": 0, "ub": 1} for r in R]
    V += [{"name": f"y[{r},{v}]", "type": "binary", "lb": 0, "ub": 1} for r in R for v in V_set]
    V += [{"name": f"z[{v}]", "type": "binary", "lb": 0, "ub": 1} for v in V_set]
    V += [{"name": f"s[{r}]", "type": "continuous", "lb": t_lo, "ub": t_hi} for r in R]
    V += [{"name": f"e[{r}]", "type": "continuous", "lb": t_lo, "ub": t_hi} for r in R]
    V += [{"name": f"d[{r},{h}]", "type": "binary", "lb": 0, "ub": 1} for (r, h) in P]

    obj = {f"u[{o}]": -W for o in O}
    for v in V_set:
        obj[f"z[{v}]"] = 1.0

    C = []
    for o in O:
        C.append({"name": f"order_cov[{o}]", "coefficients": {f"x[{ord_rt[o]}]": 1, f"u[{o}]": -1}, "sense": "=", "rhs": 0})
    for r in R:
        co = {f"y[{r},{v}]": 1 for v in V_set}
        co[f"x[{r}]"] = -1
        C.append({"name": f"route_cov[{r}]", "coefficients": co, "sense": "=", "rhs": 0})
        C.append({"name": f"lb_s[{r}]", "coefficients": {f"s[{r}]": 1}, "sense": ">=", "rhs": bE[r]})
        C.append({"name": f"ub_s[{r}]", "coefficients": {f"s[{r}]": 1}, "sense": "<=", "rhs": bL[r]})
        C.append({"name": f"lb_e[{r}]", "coefficients": {f"e[{r}]": 1}, "sense": ">=", "rhs": fE[r]})
        C.append({"name": f"ub_e[{r}]", "coefficients": {f"e[{r}]": 1}, "sense": "<=", "rhs": fL[r]})
        C.append({"name": f"rel_se[{r}]", "coefficients": {f"s[{r}]": 1, f"e[{r}]": -1}, "sense": "=", "rhs": -dur[r]})
        for v in V_set:
            C.append({"name": f"lb_yz[{r},{v}]", "coefficients": {f"y[{r},{v}]": 1, f"z[{v}]": -1}, "sense": "<=", "rhs": 0})
    for v in V_set:
        co = {f"y[{r},{v}]": 1 for r in R}
        co[f"z[{v}]"] = -1
        C.append({"name": f"ub_yz[{v}]", "coefficients": co, "sense": ">=", "rhs": 0})
    for (r, h) in P:
        if r < h:
            C.append({"name": f"rbh[{r},{h}]", "coefficients": {f"s[{h}]": 1, f"e[{r}]": -1, f"d[{r},{h}]": -t_hi}, "sense": ">=", "rhs": -t_hi})
            C.append({"name": f"hbr[{r},{h}]", "coefficients": {f"s[{r}]": 1, f"e[{h}]": -1, f"d[{h},{r}]": -t_hi}, "sense": ">=", "rhs": -t_hi})
            for v in V_set:
                C.append({"name": f"rel_dy[{r},{h},{v}]", "coefficients": {f"y[{r},{v}]": 1, f"y[{h},{v}]": 1, f"d[{r},{h}]": -1, f"d[{h},{r}]": -1}, "sense": "<=", "rhs": 1})

    return {"variables": V, "objective": {"sense": "min", "coefficients": obj, "constant": 0}, "constraints": C}
