def build_model():
    teams = read_csv("data/teams.csv")
    M = [r["team"] for r in teams]
    T = len(M) - 1
    W = list(range(1, T + 1))
    x = {(m, n, t): f"x[{m},{n},{t}]" for m in M for n in M for t in W}

    variables = [{"name": x[k], "type": "binary", "lb": 0, "ub": 1} for k in x]
    objective = {"sense": "min", "coefficients": {}, "constant": 0}
    constraints = []
    for m in M:
        for t in W:
            constraints.append({"name": f"no_self[{m},{t}]", "coefficients": {x[m, m, t]: 1}, "sense": "=", "rhs": 0})
            c = {}
            for n in M:
                c[x[m, n, t]] = c.get(x[m, n, t], 0) + 1
                c[x[n, m, t]] = c.get(x[n, m, t], 0) + 1
            constraints.append({"name": f"one_game[{m},{t}]", "coefficients": c, "sense": "<=", "rhs": 1})
        home = {x[m, n, t]: 1 for n in M for t in W}
        constraints.append({"name": f"home_min[{m}]", "coefficients": home, "sense": ">=", "rhs": T // 2})
        constraints.append({"name": f"home_max[{m}]", "coefficients": home, "sense": "<=", "rhs": T // 2 + 1})
        for t in range(1, T - 1):
            constraints.append({"name": f"away_window[{m},{t}]", "coefficients": {x[n, m, s]: 1 for n in M for s in range(t, t + 3)}, "sense": "<=", "rhs": 2})
    for m in M:
        for n in M:
            if m != n:
                c = {}
                for t in W:
                    c[x[m, n, t]] = 1
                    c[x[n, m, t]] = 1
                constraints.append({"name": f"meet_once[{m},{n}]", "coefficients": c, "sense": "=", "rhs": 1})
    f = M[0]
    others = [n for n in M if n != f]
    for t in W:
        n = others[t - 1]
        k = (f, n, t) if t % 2 == 1 else (n, f, t)
        constraints.append({"name": f"fixed_schedule[{t}]", "coefficients": {x[k]: 1}, "sense": "=", "rhs": 1})
    return {"variables": variables, "objective": objective, "constraints": constraints}
