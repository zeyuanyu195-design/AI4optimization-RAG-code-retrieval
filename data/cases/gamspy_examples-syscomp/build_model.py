def build_model():
    rhs_rows = read_csv("data/rhs.csv")
    mat_rows = read_csv("data/matrix.csv")
    I = [r["equation"] for r in rhs_rows]
    b_re = {r["equation"]: float(r["real_rhs"]) for r in rhs_rows}
    b_im = {r["equation"]: float(r["imag_rhs"]) for r in rhs_rows}
    a_re = {(r["equation"], r["variable"]): float(r["real_coeff"]) for r in mat_rows}
    a_im = {(r["equation"], r["variable"]): float(r["imag_coeff"]) for r in mat_rows}

    rx = {j: f"rx[{j}]" for j in I}
    ix = {j: f"ix[{j}]" for j in I}
    variables = (
        [{"name": rx[j], "type": "continuous", "lb": None, "ub": None} for j in I]
        + [{"name": ix[j], "type": "continuous", "lb": None, "ub": None} for j in I]
    )

    constraints = []
    for i in I:
        real_coef = {}
        imag_coef = {}
        for j in I:
            if a_re[i, j] != 0.0:
                real_coef[rx[j]] = a_re[i, j]
                imag_coef[ix[j]] = a_re[i, j]
            if a_im[i, j] != 0.0:
                real_coef[ix[j]] = -a_im[i, j]
                imag_coef[rx[j]] = a_im[i, j]
        constraints.append({"name": f"real[{i}]", "coefficients": real_coef, "sense": "=", "rhs": b_re[i]})
        constraints.append({"name": f"imag[{i}]", "coefficients": imag_coef, "sense": "=", "rhs": b_im[i]})

    return {
        "variables": variables,
        "objective": {"sense": "min", "coefficients": {}, "constant": 0},
        "constraints": constraints,
    }
