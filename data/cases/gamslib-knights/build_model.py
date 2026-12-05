def build_model():
    I = [r["index"] for r in read_csv("data/board_lines.csv")]
    moves = read_csv("data/knight_moves.csv")
    sz = len(I)
    x = {(i, j): f"x[{i},{j}]" for i in I for j in I}

    variables = [{"name": x[i, j], "type": "binary", "lb": 0, "ub": 1} for i in I for j in I]
    variables.append({"name": "total", "type": "continuous", "lb": None, "ub": None})

    constraints = []
    tot_coef = {x[i, j]: -1 for i in I for j in I}
    tot_coef["total"] = 1
    constraints.append({"name": "deftotal", "coefficients": tot_coef, "sense": "=", "rhs": 0})

    for m in moves:
        mv = m["move"]
        dh = int(float(m["h_offset"]))
        dv = int(float(m["v_offset"]))
        for r in range(sz):
            nr = r + dh
            if 0 <= nr < sz:
                for c in range(sz):
                    nc = c + dv
                    if 0 <= nc < sz:
                        i, j, ip, jp = I[r], I[c], I[nr], I[nc]
                        constraints.append({"name": f"defmovex[{mv},{i},{j}]", "coefficients": {x[i, j]: 1, x[ip, jp]: 1}, "sense": "<=", "rhs": 1})

    return {"variables": variables, "objective": {"sense": "max", "coefficients": {"total": 1}, "constant": 0}, "constraints": constraints}
