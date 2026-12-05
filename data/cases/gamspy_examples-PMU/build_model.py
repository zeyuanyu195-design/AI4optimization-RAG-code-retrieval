def build_model():
    B = [b for (b,) in read_csv_rows("data/buses.csv")[1:]]
    E = read_csv_rows("data/branches.csv")[1:]
    cx = {(u, v) for u, v in E} | {(v, u) for u, v in E}
    x = {b: f"PMU[{b}]" for b in B}
    V = [{"name": x[b], "type": "binary", "lb": 0, "ub": 1} for b in B]
    C = [
        {
            "name": f"obs[{b}]",
            "coefficients": {x[b]: 1 + int((b, b) in cx), **{x[n]: 1 for n in B if n != b and (b, n) in cx}},
            "sense": ">=",
            "rhs": 1,
        }
        for b in B
    ]
    return {"variables": V, "objective": {"sense": "min", "coefficients": {x[b]: 1 for b in B}, "constant": 0}, "constraints": C}
