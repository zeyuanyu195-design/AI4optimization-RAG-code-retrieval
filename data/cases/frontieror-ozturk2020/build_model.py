def build_model():
    d = read_json("data/instance.json")
    N, M, Cap, jobs = int(d["num_jobs"]), int(d["num_machines"]), float(d["batch_capacity"]), d["jobs"]
    r = [float(jobs[j]["release_date"]) for j in range(N)]
    p = [float(jobs[j]["processing_time"]) for j in range(N)]
    v = [float(jobs[j]["size"]) for j in range(N)]
    Q = sum(r) + sum(p) + max(r) + max(p)
    J, K, MS = range(N), range(N), range(M)
    x = {(j, k, m): f"x_{j}_{k}_{m}" for j in J for k in K for m in MS}
    pb = {(k, m): f"p_{k}_{m}" for k in K for m in MS}
    S = {(k, m): f"S_{k}_{m}" for k in K for m in MS}
    C = {j: f"C_{j}" for j in J}
    V = [{"name": nm, "type": "binary", "lb": 0, "ub": 1} for nm in x.values()]
    V += [{"name": nm, "type": "continuous", "lb": 0, "ub": None} for nm in (*pb.values(), *S.values(), *C.values())]
    rows = []
    for j in J:
        rows.append(({x[j, k, m]: 1 for k in K for m in MS}, "=", 1))
    for k in K:
        for m in MS:
            rows.append(({x[j, k, m]: v[j] for j in J}, "<=", Cap))
    for j in J:
        for k in K:
            for m in MS:
                rows.append(({pb[k, m]: 1, x[j, k, m]: -p[j]}, ">=", 0))
                rows.append(({S[k, m]: 1, x[j, k, m]: -r[j]}, ">=", 0))
                rows.append(({C[j]: 1, S[k, m]: -1, pb[k, m]: -1, x[j, k, m]: -Q}, ">=", -Q))
    for k in range(1, N):
        for m in MS:
            rows.append(({S[k, m]: 1, S[k - 1, m]: -1, pb[k - 1, m]: -1}, ">=", 0))
    return {
        "variables": V,
        "objective": {"sense": "min", "coefficients": {C[j]: 1 for j in J}, "constant": 0},
        "constraints": [{"name": f"c{i}", "coefficients": co, "sense": s, "rhs": b} for i, (co, s, b) in enumerate(rows)],
    }
