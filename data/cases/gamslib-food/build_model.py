def build_model():
    M = [r["month"] for r in read_csv("data/months.csv")]
    oils = read_csv("data/oils.csv")
    P = [r["oil"] for r in oils]
    PV = [r["oil"] for r in oils if r["category"] == "vegetable"]
    PNV = [r["oil"] for r in oils if r["category"] == "non_vegetable"]
    P_req = [r["oil"] for r in oils if r["required_with_vegetable"] == "1"]
    h = {r["oil"]: float(r["hardness"]) for r in oils}
    stock = {r["oil"]: float(r["initial_final_stock"]) for r in oils}
    cost = {(r["month"], r["oil"]): float(r["cost"]) for r in read_csv("data/oil_costs.csv")}
    par = {r["parameter"]: float(r["value"]) for r in read_csv("data/parameters.csv")}

    k_store = par["max_storage"]
    u_pv = par["max_use_vegetable"]
    u_pnv = par["max_use_non_vegetable"]
    l_use = par["min_use_per_oil"]
    n_max = par["max_oils_in_blend"]
    sp = par["sales_price"]
    sc = par["storage_cost"]
    hmin = par["min_hardness"]
    hmax = par["max_hardness"]

    variables = []
    obj = {}
    for m in M:
        pn = f"produce[{m}]"
        variables.append({"name": pn, "type": "continuous", "lb": 0, "ub": None})
        obj[pn] = sp
        for p in P:
            un = f"use[{m},{p}]"
            bn = f"buy[{m},{p}]"
            sn = f"store[{m},{p}]"
            in_ = f"induse[{m},{p}]"
            variables.append({"name": un, "type": "continuous", "lb": 0, "ub": None})
            variables.append({"name": bn, "type": "continuous", "lb": 0, "ub": None})
            slb = stock[p] if m == M[-1] else 0
            sub = stock[p] if m == M[-1] else k_store
            variables.append({"name": sn, "type": "continuous", "lb": slb, "ub": sub})
            variables.append({"name": in_, "type": "binary", "lb": 0, "ub": 1})
            obj[bn] = -cost[(m, p)]
            obj[sn] = -sc

    constraints = []
    for k, m in enumerate(M):
        constraints.append({"name": f"defusepv[{m}]", "coefficients": {f"use[{m},{p}]": 1 for p in PV}, "sense": "<=", "rhs": u_pv})
        constraints.append({"name": f"defusepnv[{m}]", "coefficients": {f"use[{m},{p}]": 1 for p in PNV}, "sense": "<=", "rhs": u_pnv})
        c_prod = {f"produce[{m}]": 1}
        c_hmin = {f"produce[{m}]": -hmin}
        c_hmax = {f"produce[{m}]": -hmax}
        for p in P:
            c_prod[f"use[{m},{p}]"] = -1
            c_hmin[f"use[{m},{p}]"] = h[p]
            c_hmax[f"use[{m},{p}]"] = h[p]
        constraints.append({"name": f"defproduce[{m}]", "coefficients": c_prod, "sense": "=", "rhs": 0})
        constraints.append({"name": f"defhmin[{m}]", "coefficients": c_hmin, "sense": ">=", "rhs": 0})
        constraints.append({"name": f"defhmax[{m}]", "coefficients": c_hmax, "sense": "<=", "rhs": 0})
        constraints.append({"name": f"maxnuse[{m}]", "coefficients": {f"induse[{m},{p}]": 1 for p in P}, "sense": "<=", "rhs": n_max})
        for r_oil in P_req:
            c_log = {f"induse[{m},{p}]": 1 for p in PV}
            c_log[f"induse[{m},{r_oil}]"] = c_log.get(f"induse[{m},{r_oil}]", 0) - len(PV)
            constraints.append({"name": f"deflogic[{m},{r_oil}]", "coefficients": c_log, "sense": "<=", "rhs": 0})
        for p in P:
            c_bal = {f"buy[{m},{p}]": 1, f"use[{m},{p}]": -1, f"store[{m},{p}]": -1}
            if k > 0:
                c_bal[f"store[{M[k - 1]},{p}]"] = 1
                rhs_bal = 0.0
            else:
                rhs_bal = -stock[p]
            constraints.append({"name": f"stockbal[{m},{p}]", "coefficients": c_bal, "sense": "=", "rhs": rhs_bal})
            constraints.append({"name": f"minuse[{m},{p}]", "coefficients": {f"use[{m},{p}]": 1, f"induse[{m},{p}]": -l_use}, "sense": ">=", "rhs": 0})
            up_p = u_pv if p in PV else u_pnv
            constraints.append({"name": f"maxuse[{m},{p}]", "coefficients": {f"use[{m},{p}]": 1, f"induse[{m},{p}]": -up_p}, "sense": "<=", "rhs": 0})

    return {"variables": variables, "objective": {"sense": "max", "coefficients": obj, "constant": 0}, "constraints": constraints}
