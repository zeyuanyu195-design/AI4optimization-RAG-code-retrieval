def build_model():
    R = [r["row"] for r in read_csv("data/rows.csv")]
    C = [r["col"] for r in read_csv("data/columns.csv")]
    S = set((r["row"], r["col"]) for r in read_csv("data/start_square.csv"))
    par = {r["parameter"]: float(r["value"]) for r in read_csv("data/parameters.csv")}
    L2 = round(par["squared_move_length"])
    s0 = par["start_move_number"]
    N = len(R) * len(C)
    ord_r = {r: idx + 1 for idx, r in enumerate(R)}
    ord_c = {c: idx + 1 for idx, c in enumerate(C)}

    M = [
        (r, c, rp, cp)
        for r in R
        for c in C
        for rp in R
        for cp in C
        if (ord_r[r] - ord_r[rp]) ** 2 + (ord_c[c] - ord_c[cp]) ** 2 == L2
    ]
    xm = {m: f"xm[{m[0]},{m[1]},{m[2]},{m[3]}]" for m in M}
    nm = {(r, c): f"nm[{r},{c}]" for r in R for c in C}

    variables = [{"name": xm[m], "type": "binary", "lb": 0, "ub": 1} for m in M]
    for r in R:
        for c in C:
            is_start = (r, c) in S
            variables.append({
                "name": nm[r, c],
                "type": "continuous",
                "lb": s0 if is_start else 0,
                "ub": s0 if is_start else None,
            })

    objective = {"sense": "min", "coefficients": {xm[m]: 1.0 for m in M}, "constant": 0}
    constraints = []
    for r in R:
        for c in C:
            constraints.append({
                "name": f"deffrom[{r},{c}]",
                "coefficients": {xm[m]: 1.0 for m in M if m[0] == r and m[1] == c},
                "sense": "=",
                "rhs": 1.0,
            })
            constraints.append({
                "name": f"defto[{r},{c}]",
                "coefficients": {xm[m]: 1.0 for m in M if m[2] == r and m[3] == c},
                "sense": "=",
                "rhs": 1.0,
            })
    for m in M:
        r, c, rp, cp = m
        if (rp, cp) not in S:
            constraints.append({
                "name": f"deforder[{r},{c},{rp},{cp}]",
                "coefficients": {nm[r, c]: 1.0, nm[rp, cp]: -1.0, xm[m]: float(N)},
                "sense": "<=",
                "rhs": float(N - 1),
            })
    return {"variables": variables, "objective": objective, "constraints": constraints}
