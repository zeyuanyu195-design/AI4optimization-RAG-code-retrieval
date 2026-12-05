def build_model():
    data = read_json("data/instance.json")
    P = list(range(data["num_patients"]))
    H = list(range(data["num_hospitals"]))
    D = list(range(data["num_days"]))
    R = list(range(data["num_ors_per_hospital"]))
    S = list(range(data["num_scenarios"]))
    inv_S = 1.0 / data["num_scenarios"]

    patients = data["patients"]
    P_mand = [p["patient_id"] for p in patients if p["is_mandatory"]]
    P_opt = [p["patient_id"] for p in patients if not p["is_mandatory"]]
    c_sched = {(int(k) - 1, p["patient_id"]): float(v) for p in patients for k, v in p["c_sched_per_day"].items()}
    c_unsched = {p["patient_id"]: float(p["c_unsched"]) for p in patients}
    c_cancel = {p["patient_id"]: float(p["c_cancel"]) for p in patients}

    B, F, G = {}, {}, {}
    for h_data in data["hospitals"]:
        hid = h_data["hospital_id"]
        for d_data in h_data["days"]:
            did = d_data["day_id"]
            B[hid, did] = float(d_data["B_hd"])
            F[hid, did] = float(d_data["F_hd"])
            G[hid, did] = float(d_data["G_hd"])

    T_s = {(sc["scenario_id"], p): float(sc["surgery_durations_minutes"][p]) for sc in data["scenarios"] for p in P}

    u = {(h, d): f"u_{h}_{d}" for h in H for d in D}
    y = {(h, d, r): f"y_{h}_{d}_{r}" for h in H for d in D for r in R}
    x = {(h, d, p, r): f"x_{h}_{d}_{p}_{r}" for h in H for d in D for p in P for r in R}
    w = {p: f"w_{p}" for p in P_opt}
    z = {(s, h, d, p, r): f"z_{s}_{h}_{d}_{p}_{r}" for s in S for h in H for d in D for p in P for r in R}

    names = [u[h, d] for h in H for d in D] + [y[h, d, r] for h in H for d in D for r in R]
    names += [x[h, d, p, r] for h in H for d in D for p in P for r in R] + [w[p] for p in P_opt]
    names += [z[s, h, d, p, r] for s in S for h in H for d in D for p in P for r in R]
    variables = [{"name": nm, "type": "binary", "lb": 0, "ub": 1} for nm in names]

    obj = {u[h, d]: G[h, d] for h in H for d in D}
    obj.update({y[h, d, r]: F[h, d] for h in H for d in D for r in R})
    obj.update({x[h, d, p, r]: c_sched[d, p] + c_cancel[p] for h in H for d in D for p in P for r in R})
    obj.update({w[p]: c_unsched[p] for p in P_opt})
    obj.update({z[s, h, d, p, r]: -inv_S * c_cancel[p] for s in S for h in H for d in D for p in P for r in R})

    rows = []
    for p in P_mand:
        rows.append(({x[h, d, p, r]: 1.0 for h in H for d in D for r in R}, "=", 1.0))
    for p in P_opt:
        co = {x[h, d, p, r]: 1.0 for h in H for d in D for r in R}
        co[w[p]] = 1.0
        rows.append((co, "=", 1.0))
    for h in H:
        for d in D:
            for r in R:
                if r > 0:
                    rows.append(({y[h, d, r]: 1.0, y[h, d, r - 1]: -1.0}, "<=", 0.0))
                    co = {x[h, d, p, r]: c_cancel[p] for p in P}
                    co.update({x[h, d, p, r - 1]: -c_cancel[p] for p in P})
                    rows.append((co, "<=", 0.0))
                rows.append(({y[h, d, r]: 1.0, u[h, d]: -1.0}, "<=", 0.0))
                for p in P:
                    rows.append(({x[h, d, p, r]: 1.0, y[h, d, r]: -1.0}, "<=", 0.0))
    for s in S:
        for h in H:
            for d in D:
                for r in R:
                    co = {z[s, h, d, p, r]: T_s[s, p] for p in P}
                    co[y[h, d, r]] = -B[h, d]
                    rows.append((co, "<=", 0.0))
                    for p in P:
                        rows.append(({z[s, h, d, p, r]: 1.0, x[h, d, p, r]: -1.0}, "<=", 0.0))

    constraints = [{"name": f"c{i}", "coefficients": c, "sense": s, "rhs": b} for i, (c, s, b) in enumerate(rows)]
    return {"variables": variables, "objective": {"sense": "min", "coefficients": obj, "constant": 0.0}, "constraints": constraints}
