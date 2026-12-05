def build_model():
    B = [b for (b,) in read_csv_rows("data/buses.csv")[1:]]
    E = read_csv_rows("data/branches.csv")[1:]
    par = {k: float(v) for k, v in read_csv_rows("data/parameters.csv")[1:]}
    cx = {(u, v) for u, v in E} | {(v, u) for u, v in E}
    x = {b: f"PMU[{b}]" for b in B}
    a = {b: f"alpha[{b}]" for b in B}
    V = [{"name": x[b], "type": "binary", "lb": 0, "ub": 1} for b in B] + [{"name": a[b], "type": "binary", "lb": 0, "ub": 1} for b in B]
    C = [{"name": "pmu_limit", "coefficients": {x[b]: 1 for b in B}, "sense": "<=", "rhs": par["max_pmus"]}]
    for b in B:
        C.append(
            {
                "name": f"obs[{b}]",
                "coefficients": {x[b]: 1 + int((b, b) in cx), **{x[n]: 1 for n in B if n != b and (b, n) in cx}, a[b]: -1},
                "sense": ">=",
                "rhs": 0,
            }
        )
    return {"variables": V, "objective": {"sense": "max", "coefficients": {a[b]: 1 for b in B}, "constant": 0}, "constraints": C}
