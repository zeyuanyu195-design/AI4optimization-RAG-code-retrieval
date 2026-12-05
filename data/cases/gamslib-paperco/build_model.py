def build_model():
    sup_rows = read_csv("data/log_suppliers.csv")
    wood_rows = read_csv("data/wood_products.csv")
    pulp_rows = read_csv("data/pulp_types.csv")
    paper_rows = read_csv("data/paper_types.csv")
    wp_rows = read_csv("data/wood_to_pulp.csv")
    pq_rows = read_csv("data/pulp_to_paper.csv")
    params = {r["parameter"]: float(r["value"]) for r in read_csv("data/parameters.csv")}

    L = [r["supplier"] for r in sup_rows]
    W = [r["wood_product"] for r in wood_rows]
    P = [r["pulp_type"] for r in pulp_rows]
    Q = [r["paper_type"] for r in paper_rows]

    pc = {r["wood_product"]: float(r["wood_price"]) for r in wood_rows}
    pp = {r["pulp_type"]: float(r["pulp_price"]) for r in pulp_rows}
    s_max = {r["pulp_type"]: float(r["max_sales"]) for r in pulp_rows}
    b_max = {r["pulp_type"]: float(r["max_purchase"]) for r in pulp_rows}

    pq = {r["paper_type"]: float(r["sales_price"]) for r in paper_rows}
    q_min = {r["paper_type"]: float(r["min_sales"]) for r in paper_rows}
    q_max = {r["paper_type"]: float(r["max_sales"]) for r in paper_rows}

    ap = {(r["wood_product"], r["pulp_type"]): float(r["input_req"]) for r in wp_rows}
    cw = {(r["wood_product"], r["pulp_type"]): float(r["shipment_cost"]) for r in wp_rows}
    aq = {(r["pulp_type"], r["paper_type"]): float(r["input_req"]) for r in pq_rows}
    cp = {(r["pulp_type"], r["paper_type"]): float(r["shipment_cost"]) for r in pq_rows}

    plog = params["log_price"]
    gamma = params["log_yield"]

    logs = {l: f"logs[{l}]" for l in L}
    xw = {(w, p): f"xw[{w},{p}]" for w in W for p in P}
    pulp = {p: f"pulp[{p}]" for p in P}
    xp = {(p, q): f"xp[{p},{q}]" for p in P for q in Q}
    paper = {q: f"paper[{q}]" for q in Q}
    sales = {p: f"sales[{p}]" for p in P}
    purchase = {p: f"purchase[{p}]" for p in P}

    variables = [{"name": logs[l], "type": "continuous", "lb": 0, "ub": None} for l in L]
    variables.extend([{"name": xw[w, p], "type": "continuous", "lb": 0, "ub": None} for w in W for p in P])
    variables.extend([{"name": pulp[p], "type": "continuous", "lb": 0, "ub": None} for p in P])
    variables.extend([{"name": xp[p, q], "type": "continuous", "lb": 0, "ub": None} for p in P for q in Q])
    variables.extend([{"name": paper[q], "type": "continuous", "lb": q_min[q], "ub": q_max[q]} for q in Q])
    variables.extend([{"name": sales[p], "type": "continuous", "lb": 0, "ub": s_max[p]} for p in P])
    variables.extend([{"name": purchase[p], "type": "continuous", "lb": 0, "ub": b_max[p]} for p in P])

    obj_coeffs = {}
    for l in L:
        obj_coeffs[logs[l]] = -plog
    for w in W:
        for p in P:
            obj_coeffs[xw[w, p]] = -(cw[w, p] + pc[w])
    for p in P:
        for q in Q:
            obj_coeffs[xp[p, q]] = -cp[p, q]
    for q in Q:
        obj_coeffs[paper[q]] = pq[q]
    for p in P:
        obj_coeffs[sales[p]] = pp[p]
        obj_coeffs[purchase[p]] = -pp[p]

    objective = {"sense": "max", "coefficients": obj_coeffs, "constant": 0}

    logbal_coeffs = {logs[l]: gamma for l in L}
    logbal_coeffs.update({xw[w, p]: -1.0 for w in W for p in P})
    constraints = [{"name": "logbal", "coefficients": logbal_coeffs, "sense": "=", "rhs": 0.0}]

    for w in W:
        for p in P:
            constraints.append({
                "name": f"wbal[{w},{p}]",
                "coefficients": {xw[w, p]: 1.0, pulp[p]: -ap[w, p]},
                "sense": "=",
                "rhs": 0.0,
            })
    for p in P:
        pbal_coeffs = {xp[p, q]: 1.0 for q in Q}
        pbal_coeffs[purchase[p]] = -1.0
        pbal_coeffs[sales[p]] = 1.0
        pbal_coeffs[pulp[p]] = -1.0
        constraints.append({"name": f"pbal[{p}]", "coefficients": pbal_coeffs, "sense": "=", "rhs": 0.0})

    for p in P:
        for q in Q:
            constraints.append({
                "name": f"qbal[{p},{q}]",
                "coefficients": {xp[p, q]: 1.0, paper[q]: -aq[p, q]},
                "sense": "=",
                "rhs": 0.0,
            })

    return {"variables": variables, "objective": objective, "constraints": constraints}
