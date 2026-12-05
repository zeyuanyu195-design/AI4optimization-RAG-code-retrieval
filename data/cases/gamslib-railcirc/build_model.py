def build_model():
    trips = read_csv("data/trips.csv")
    units = read_csv("data/train_unit_types.csv")
    par = {r["parameter"]: float(r["value"]) for r in read_csv("data/parameters.csv")}
    U = [r["unit_type"] for r in units]
    seats = {(r["unit_type"], "first"): float(r["first_class_seats"]) for r in units}
    seats.update({(r["unit_type"], "second"): float(r["second_class_seats"]) for r in units})
    cars = {r["unit_type"]: float(r["cars"]) for r in units}
    cost = {r["unit_type"]: float(r["cost"]) for r in units}
    dem = {}
    events = {}
    for r in trips:
        a = (r["from_station"], r["departure"], r["to_station"], r["arrival"])
        old = dem.get(a, (0.0, 0.0))
        dem[a] = (old[0] + float(r["first_class_demand"]), old[1] + float(r["second_class_demand"]))
        events[(a[0], a[1])] = 1
        events[(a[2], a[3])] = 1
    service = sorted(dem.keys())
    station_arcs = []
    overnight = []
    for st in sorted(set(e[0] for e in events)):
        times = sorted(e[1] for e in events if e[0] == st)
        for k in range(len(times) - 1):
            station_arcs.append((st, times[k], st, times[k + 1]))
        overnight.append((st, times[-1], st, times[0]))
    arcs = service + station_arcs + overnight
    f = {(u, a): f"f[{u},{a[0]}.{a[1]}-{a[2]}.{a[3]}]" for u in U for a in arcs}

    V = [{"name": f[u, a], "type": "integer", "lb": 0, "ub": None} for u in U for a in arcs]
    obj = {f[u, a]: cost[u] for u in U for a in overnight}
    C = []
    for u in U:
        for ev in sorted(events):
            c = {}
            for a in arcs:
                if (a[2], a[3]) == ev:
                    c[f[u, a]] = c.get(f[u, a], 0) + 1
                if (a[0], a[1]) == ev:
                    c[f[u, a]] = c.get(f[u, a], 0) - 1
            C.append({"name": f"flow[{u},{ev[0]}.{ev[1]}]", "coefficients": c, "sense": "=", "rhs": 0})
    for a in service:
        for ci, cl in enumerate(["first", "second"]):
            C.append({"name": f"seats_{cl}[{a[0]}.{a[1]}]", "coefficients": {f[u, a]: seats[(u, cl)] for u in U},
                      "sense": ">=", "rhs": dem[a][ci]})
        C.append({"name": f"maxcars[{a[0]}.{a[1]}]", "coefficients": {f[u, a]: cars[u] for u in U},
                  "sense": "<=", "rhs": par["max_cars_per_trip"]})
    return {"variables": V, "objective": {"sense": "min", "coefficients": obj, "constant": 0}, "constraints": C}
