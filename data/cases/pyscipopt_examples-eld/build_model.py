def build_model():
    urows = read_csv("data/units.csv")
    par = {r["parameter"]: float(r["value"]) for r in read_csv("data/parameters.csv")}
    dem, n = par["demand"], int(par["num_subintervals"])
    pi = 3.141592653589793

    V, C = [], []
    p_var, F_var = {}, {}
    for r in urows:
        u = int(r["unit"])
        a, b, c = float(r["a"]), float(r["b"]), float(r["c"])
        e, f, pmin, pmax = float(r["e"]), float(r["f"]), float(r["p_min"]), float(r["p_max"])
        fe = f if f != 0.0 else pi / (pmax - pmin)
        rat = fe * (pmax - pmin) / pi
        nv = int(rat) if int(rat) == rat else int(rat) + 1
        cand = []
        for i in range(nv + 1):
            p0 = pmin + i * pi / fe
            if p0 >= pmax - 1e-12:
                cand.append(pmax)
                break
            for j in range(n):
                pv = p0 + j * pi / fe / n
                if pv >= pmax:
                    break
                cand.append(pv)
        X, Y = [], []
        for pv in cand:
            ang = abs(f * (pmin - pv))
            rem = ang - int(ang / pi) * pi
            if rem > 0.5 * pi:
                rem = pi - rem
            s, term = 0.0, rem
            for m in range(1, 12):
                s += term
                term *= -rem * rem / ((2 * m) * (2 * m + 1))
            X.append(pv)
            Y.append(a + b * pv + c * pv * pv + abs(e * s))

        m_u = len(X) - 1
        G_u = [g for g in range(16) if (1 << g) >= m_u][0]
        pu, Fu = f"p[{u}]", f"F[{u}]"
        p_var[u], F_var[u] = pu, Fu
        V.append({"name": pu, "type": "continuous", "lb": pmin, "ub": pmax})
        V.append({"name": Fu, "type": "continuous", "lb": 0.0, "ub": None})
        zn = [f"z[{u},{k}]" for k in range(m_u + 1)]
        gn = [f"g[{u},{bit}]" for bit in range(G_u)]
        V += [{"name": zn[k], "type": "continuous", "lb": 0.0, "ub": 1.0} for k in range(m_u + 1)]
        V += [{"name": gn[bit], "type": "binary", "lb": 0, "ub": 1} for bit in range(G_u)]

        C.append({"name": f"p_int[{u}]", "coefficients": {**{zn[k]: X[k] for k in range(m_u + 1)}, pu: -1.0}, "sense": "=", "rhs": 0.0})
        C.append({"name": f"F_int[{u}]", "coefficients": {**{zn[k]: Y[k] for k in range(m_u + 1)}, Fu: -1.0}, "sense": "=", "rhs": 0.0})
        C.append({"name": f"conv[{u}]", "coefficients": {zn[k]: 1.0 for k in range(m_u + 1)}, "sense": "=", "rhs": 1.0})
        for bit in range(G_u):
            zeros, ones = [0], []
            for k in range(1, m_u + 1):
                gk = k ^ (k >> 1)
                gk1 = (k - 1) ^ ((k - 1) >> 1)
                if ((gk >> bit) & 1) == 1 and ((gk1 >> bit) & 1) == 1:
                    ones.append(k)
                if ((gk >> bit) & 1) == 0 and ((gk1 >> bit) & 1) == 0:
                    zeros.append(k)
            C.append({"name": f"sos_one[{u},{bit}]", "coefficients": {**{zn[k]: 1.0 for k in ones}, gn[bit]: -1.0}, "sense": "<=", "rhs": 0.0})
            C.append({"name": f"sos_zero[{u},{bit}]", "coefficients": {**{zn[k]: 1.0 for k in zeros}, gn[bit]: 1.0}, "sense": "<=", "rhs": 1.0})

    C.append({"name": "demand", "coefficients": {p_var[int(r["unit"])]: 1.0 for r in urows}, "sense": "=", "rhs": dem})
    obj = {F_var[int(r["unit"])]: 1.0 for r in urows}
    return {"variables": V, "objective": {"sense": "min", "coefficients": obj, "constant": 0.0}, "constraints": C}
