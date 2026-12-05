def build_model():
    ind_rows = read_csv("data/industries.csv")
    io_rows = read_csv("data/io_coefficients.csv")
    yr_rows = read_csv("data/years.csv")

    I = [r["industry"] for r in ind_rows]
    stock0 = {r["industry"]: float(r["initial_stock"]) for r in ind_rows}
    cap0 = {r["industry"]: float(r["initial_capacity"]) for r in ind_rows}
    demand = {r["industry"]: float(r["annual_demand"]) for r in ind_rows}
    labor_p = {r["industry"]: float(r["labor_prod"]) for r in ind_rows}
    labor_c = {r["industry"]: float(r["labor_extra_cap"]) for r in ind_rows}

    a = {(r["input_industry"], r["output_industry"]): float(r["prod_coeff"]) for r in io_rows}
    b = {(r["input_industry"], r["output_industry"]): float(r["cap_coeff"]) for r in io_rows}

    H = [int(r["year"]) for r in yr_rows]
    T = [int(r["year"]) for r in yr_rows if int(r["is_active"]) == 1]
    t1, t2, t3 = T[0], T[1], T[2]
    t_last = T[-1]
    t_post = H[-1]
    T_mid = T[1:-1]

    n = len(I)
    mat = [[(1.0 if r == c else 0.0) - a.get((I[r], I[c]), 0.0) for c in range(n)] + [demand[I[r]]] for r in range(n)]
    for col in range(n):
        piv = col
        for r in range(col + 1, n):
            if abs(mat[r][col]) > abs(mat[piv][col]):
                piv = r
        mat[col], mat[piv] = mat[piv], mat[col]
        pv = mat[col][col]
        for r in range(n):
            if r != col:
                fac = mat[r][col] / pv
                for c in range(col, n + 1):
                    mat[r][c] -= fac * mat[col][c]
    static_prod = {I[r]: mat[r][n] / mat[r][r] for r in range(n)}

    variables = []
    for i in I:
        for t in H:
            variables.append({
                "name": f"production[{i},{t}]",
                "type": "continuous",
                "lb": 0,
                "ub": 0 if t == t1 else None,
            })
        for t in T:
            variables.append({"name": f"stock[{i},{t}]", "type": "continuous", "lb": 0, "ub": None})
        for t in H:
            variables.append({
                "name": f"extra_cap[{i},{t}]",
                "type": "continuous",
                "lb": 0,
                "ub": 0 if (t < t3 or t == t_post) else None,
            })

    obj_coefs = {}
    for j in I:
        for t in T:
            obj_coefs[f"production[{j},{t}]"] = labor_p[j]
            obj_coefs[f"extra_cap[{j},{t}]"] = labor_c[j]
    objective = {"sense": "max", "coefficients": obj_coefs, "constant": 0}

    constraints = []
    for i in I:
        c1 = {f"stock[{i},{t1}]": 1}
        for j in I:
            c1[f"production[{j},{t2}]"] = a[(i, j)]
            c1[f"extra_cap[{j},{t3}]"] = b[(i, j)]
        constraints.append({"name": f"balance1[{i}]", "coefficients": c1, "sense": "=", "rhs": stock0[i] - demand[i]})

    for i in I:
        for t in T_mid:
            ct = {f"production[{i},{t}]": 1, f"stock[{i},{t - 1}]": 1, f"stock[{i},{t}]": -1}
            for j in I:
                ct[f"production[{j},{t + 1}]"] = ct.get(f"production[{j},{t + 1}]", 0) - a[(i, j)]
                ct[f"extra_cap[{j},{t + 2}]"] = ct.get(f"extra_cap[{j},{t + 2}]", 0) - b[(i, j)]
            constraints.append({"name": f"balance[{i},{t}]", "coefficients": ct, "sense": "=", "rhs": demand[i]})

    for i in I:
        c5 = {f"production[{i},{t_last}]": 1, f"stock[{i},{t_last - 1}]": 1, f"stock[{i},{t_last}]": -1}
        for j in I:
            c5[f"production[{j},{t_post}]"] = -a[(i, j)]
        constraints.append({"name": f"balance_last[{i}]", "coefficients": c5, "sense": "=", "rhs": demand[i]})

    for j in I:
        constraints.append({
            "name": f"steady_prod[{j}]",
            "coefficients": {f"production[{j},{t_post}]": 1},
            "sense": ">=",
            "rhs": static_prod[j],
        })

    for j in I:
        for t in T:
            cc = {f"production[{j},{t}]": 1}
            for tau in T:
                if tau <= t:
                    cc[f"extra_cap[{j},{tau}]"] = -1
            constraints.append({"name": f"capacity[{j},{t}]", "coefficients": cc, "sense": "<=", "rhs": cap0[j]})

    return {"variables": variables, "objective": objective, "constraints": constraints}
