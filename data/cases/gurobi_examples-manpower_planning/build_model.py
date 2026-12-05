def build_model():
    sk = read_csv("data/skills.csv")
    req = read_csv("data/requirements.csv")
    p = {r["parameter"]: float(r["value"]) for r in read_csv("data/parameters.csv")}
    S = [r["skill"] for r in sk]
    rank = {r["skill"]: int(r["rank"]) for r in sk}
    cur = {r["skill"]: float(r["current_workforce"]) for r in sk}
    rook = {r["skill"]: float(r["rookie_attrition"]) for r in sk}
    vet = {r["skill"]: float(r["veteran_attrition"]) for r in sk}
    T = sorted(set(int(r["year"]) for r in req))
    dem = {(int(r["year"]), r["skill"]): float(r["demand"]) for r in req}
    hmax = {(int(r["year"]), r["skill"]): float(r["max_hiring"]) for r in req}
    by_rank = {rank[s]: s for s in S}
    uns, semi, skl = by_rank[1], by_rank[2], by_rank[3]
    variables = []
    for t in T:
        for s in S:
            variables.append({"name": f"hire[{t},{s}]", "type": "continuous", "lb": 0, "ub": hmax[(t, s)]})
            variables.append({"name": f"part[{t},{s}]", "type": "continuous", "lb": 0, "ub": p["max_parttime"]})
            for v in ["work", "layoff", "excess"]:
                variables.append({"name": f"{v}[{t},{s}]", "type": "continuous", "lb": 0, "ub": None})
            for s2 in S:
                if s2 != s:
                    variables.append({"name": f"train[{t},{s},{s2}]", "type": "continuous", "lb": 0, "ub": None})
    obj = {f"layoff[{t},{s}]": 1 for t in T for s in S}
    cons = []
    for k, t in enumerate(T):
        for s in S:
            c = {f"work[{t},{s}]": 1, f"hire[{t},{s}]": -(1 - rook[s]), f"layoff[{t},{s}]": 1}
            rhs = 0
            if k == 0:
                rhs = (1 - vet[s]) * cur[s]
            else:
                c[f"work[{T[k - 1]},{s}]"] = -(1 - vet[s])
            for s2 in S:
                if rank[s2] < rank[s]:
                    c[f"train[{t},{s2},{s}]"] = -(1 - vet[s])
                    c[f"train[{t},{s},{s2}]"] = 1
                if rank[s2] > rank[s]:
                    c[f"train[{t},{s2},{s}]"] = -(1 - p["demoted_attrition"])
                    c[f"train[{t},{s},{s2}]"] = 1
            cons.append({"name": f"balance[{t},{s}]", "coefficients": c, "sense": "=", "rhs": rhs})
            cons.append({"name": f"requirement[{t},{s}]", "coefficients": {f"work[{t},{s}]": 1, f"excess[{t},{s}]": -1, f"part[{t},{s}]": -p["parttime_productivity"]}, "sense": "=", "rhs": dem[(t, s)]})
        cons.append({"name": f"train_unskilled[{t}]", "coefficients": {f"train[{t},{uns},{semi}]": 1}, "sense": "<=", "rhs": p["max_train_unskilled"]})
        cons.append({"name": f"no_direct_train[{t}]", "coefficients": {f"train[{t},{uns},{skl}]": 1}, "sense": "=", "rhs": 0})
        cons.append({"name": f"train_semiskilled[{t}]", "coefficients": {f"train[{t},{semi},{skl}]": 1, f"work[{t},{skl}]": -p["max_train_semiskilled_ratio"]}, "sense": "<=", "rhs": 0})
        cons.append({"name": f"overmanning[{t}]", "coefficients": {f"excess[{t},{s}]": 1 for s in S}, "sense": "<=", "rhs": p["max_overmanning"]})
    return {"variables": variables, "objective": {"sense": "min", "coefficients": obj, "constant": 0}, "constraints": cons}
