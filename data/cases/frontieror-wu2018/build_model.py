def build_model():
    data = read_json("data/instance.json")
    nJ, nT, nM = data["num_items"], data["num_periods"], data["num_machines"]
    J, T, M = list(range(nJ)), list(range(nT)), list(range(nM))
    M_j = {j: [m - 1 for m in data["machine_capabilities"][j]] for j in J}
    F_m = {m: [j for j in J if m in M_j[j]] for m in M}
    mm_j = {j: float(data["max_machines_per_item_per_period"][j]) for j in J}
    d = {(j, t): float(data["demand"][j][t]) for j in J for t in T}
    hc = {j: float(data["holding_cost"][j]) for j in J}
    C = {(m, t): float(data["capacity"][m][t]) for m in M for t in T}
    init_inv = data.get("initial_inventory", [0.0] * nJ)
    I0 = {j: float(init_inv[j]) for j in J}
    pt, sc, st, pc = {}, {}, {}, {}
    for j in J:
        for m in M_j[j]:
            k = f"item_{j+1}_machine_{m+1}"
            pt[j, m] = float(data["production_time"][k])
            sc[j, m] = float(data["setup_cost"][k])
            st[j, m] = float(data["setup_time"][k])
            pc[j, m] = float(data["production_cost"][k])

    variables = []
    obj = {}
    for j in J:
        for m in M_j[j]:
            for t in T:
                xn, yn = f"X_{j}_{m}_{t}", f"Y_{j}_{m}_{t}"
                variables.append({"name": xn, "type": "continuous", "lb": 0.0, "ub": None})
                variables.append({"name": yn, "type": "binary", "lb": 0, "ub": 1})
                if pc[j, m]:
                    obj[xn] = pc[j, m]
                if sc[j, m]:
                    obj[yn] = sc[j, m]
        for t in T:
            in_name = f"I_{j}_{t}"
            variables.append({"name": in_name, "type": "continuous", "lb": 0.0, "ub": None})
            if hc[j]:
                obj[in_name] = hc[j]

    constraints = []
    for j in J:
        for t in T:
            co = {f"X_{j}_{m}_{t}": 1.0 for m in M_j[j]}
            co[f"I_{j}_{t}"] = -1.0
            rhs = d[j, t]
            if t > 0:
                co[f"I_{j}_{t-1}"] = 1.0
            else:
                rhs -= I0[j]
            constraints.append({"name": f"demand_{j}_{t}", "coefficients": co, "sense": "=", "rhs": rhs})

    for m in M:
        for t in T:
            co = {}
            for j in F_m[m]:
                co[f"X_{j}_{m}_{t}"] = pt[j, m]
                co[f"Y_{j}_{m}_{t}"] = st[j, m]
            constraints.append({"name": f"capacity_{m}_{t}", "coefficients": co, "sense": "<=", "rhs": C[m, t]})

    for j in J:
        for m in M_j[j]:
            for t in T:
                cum_d = sum(d[j, q] for q in range(t, nT))
                cap_b = max((C[m, t] - st[j, m]) / pt[j, m] if pt[j, m] > 0 else cum_d, 0.0)
                bm = min(cum_d, cap_b)
                xn, yn = f"X_{j}_{m}_{t}", f"Y_{j}_{m}_{t}"
                if bm <= 1e-10:
                    constraints.append({"name": f"bigM_zero_X_{j}_{m}_{t}", "coefficients": {xn: 1.0}, "sense": "=", "rhs": 0.0})
                    constraints.append({"name": f"bigM_zero_Y_{j}_{m}_{t}", "coefficients": {yn: 1.0}, "sense": "=", "rhs": 0.0})
                else:
                    constraints.append({"name": f"bigM_{j}_{m}_{t}", "coefficients": {xn: 1.0, yn: -bm}, "sense": "<=", "rhs": 0.0})

    for j in J:
        for t in T:
            constraints.append({
                "name": f"max_machines_{j}_{t}",
                "coefficients": {f"Y_{j}_{m}_{t}": 1.0 for m in M_j[j]},
                "sense": "<=",
                "rhs": mm_j[j],
            })

    return {
        "variables": variables,
        "objective": {"sense": "min", "coefficients": obj, "constant": 0.0},
        "constraints": constraints,
    }
