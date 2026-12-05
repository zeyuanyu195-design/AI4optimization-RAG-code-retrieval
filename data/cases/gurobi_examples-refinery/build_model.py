def build_model():
    cr, yl, bc, ep, pa = [read_csv_rows(f"data/{f}.csv")[1:] for f in ("crudes", "yields", "blending_components", "end_products", "parameters")]
    par = {k: float(v) for k, v in pa}
    C = [c for c, _ in cr]
    blim = {c: float(b) for c, b in cr}
    F, N, O, K, dy, ry, cy = [], [], [], [], {}, {}, {}
    for pr, a, b, v in yl:
        v = float(v)
        if pr == "distillation":
            dy[a, b] = v
            if b not in F:
                F.append(b)
        elif pr == "reforming":
            ry[a] = v
            N.append(a)
        else:
            cy[a, b] = v
            if a not in O:
                O.append(a)
            if b not in K:
                K.append(b)
    M, J, oc, vp, fs = [], [], {}, {}, {}
    for c, grp, o, v, f in bc:
        if grp == "motor_fuel":
            M.append(c)
            oc[c] = float(o)
        else:
            J.append(c)
            vp[c], fs[c] = float(v), float(f)
    P, G, prf, lo, hi, omin = [], [], {}, {}, {}, {}
    for p, pr, mn, mx, mo in ep:
        P.append(p)
        prf[p], lo[p], hi[p] = float(pr), float(mn), (float(mx) if mx else None)
        if float(mo) > 0:
            G.append(p)
            omin[p] = float(mo)
    T = "continuous"
    sp = [(("x", c), T, 0, blim[c]) for c in C] + [(("y", p), T, lo[p], hi[p]) for p in P]
    sp += [(("d", f), T, 0, None) for f in F] + [(("r", n), T, 0, None) for n in N] + [("rg", T, 0, None)]
    sp += [(("u", o), T, 0, None) for o in O] + [(("q", k), T, 0, None) for k in K]
    sp += [(("w", m, g), T, 0, None) for m in M for g in G] + [(("z", j), T, 0, None) for j in J] + [("s", T, 0, None)]
    Vn = {k: str(k) for k, *_ in sp}
    V = [{"name": Vn[k], "type": tp, "lb": a, "ub": b} for k, tp, a, b in sp]
    rows = [
        ({Vn["x", c]: 1 for c in C}, "<=", par["distill_cap"]),
        ({Vn["r", n]: 1 for n in N}, "<=", par["reform_cap"]),
        ({Vn["u", o]: 1 for o in O}, "<=", par["crack_cap"]),
        ({**{Vn["r", n]: ry[n] for n in N}, "rg": -1}, "=", 0),
        ({"s": par["lube_oil_factor"], Vn["y", "Lube_oil"]: -1}, "=", 0),
        ({**{Vn["z", j]: 1 for j in J}, Vn["y", "Jet_fuel"]: -1}, "=", 0),
        ({Vn["z", "Cracked_oil"]: 1, Vn["y", "Fuel_oil"]: fs["Cracked_oil"], Vn["q", "Cracked_oil"]: -1}, "=", 0),
        ({"s": 1, Vn["z", "Residuum"]: 1, Vn["y", "Fuel_oil"]: fs["Residuum"], Vn["d", "Residuum"]: -1}, "=", 0),
        ({**{Vn["w", "Cracked_gasoline", g]: 1 for g in G}, Vn["q", "Cracked_gasoline"]: -1}, "=", 0),
        ({**{Vn["w", "Reformed_gasoline", g]: 1 for g in G}, "rg": -1}, "=", 0),
        ({Vn["y", "Premium_fuel"]: 1, Vn["y", "Regular_fuel"]: -par["pmf_rmf_ratio"]}, ">=", 0),
        ({**{Vn["z", j]: vp[j] for j in J}, Vn["y", "Jet_fuel"]: -par["jet_fuel_max_vapor_pressure"]}, "<=", 0),
    ]
    for f in F:
        rows.append(({**{Vn["x", c]: dy[c, f] for c in C}, Vn["d", f]: -1}, "=", 0))
    for k in K:
        rows.append(({**{Vn["u", o]: cy[o, k] for o in O}, Vn["q", k]: -1}, "=", 0))
    for g in G:
        rows.append(({**{Vn["w", m, g]: 1 for m in M}, Vn["y", g]: -1}, "=", 0))
        rows.append(({**{Vn["w", m, g]: oc[m] for m in M}, Vn["y", g]: -omin[g]}, ">=", 0))
    for n in N:
        rows.append(({Vn["r", n]: 1, **{Vn["w", n, g]: 1 for g in G}, Vn["d", n]: -1}, "=", 0))
    for o in O:
        rows.append(({Vn["u", o]: 1, Vn["z", o]: 1, Vn["y", "Fuel_oil"]: fs[o], Vn["d", o]: -1}, "=", 0))
    return {"variables": V, "objective": {"sense": "max", "coefficients": {Vn["y", p]: prf[p] for p in P}, "constant": 0}, "constraints": [{"name": f"c{i}", "coefficients": c, "sense": s, "rhs": b} for i, (c, s, b) in enumerate(rows)]}
