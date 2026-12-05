def build_model():
    p_raw = {r["parameter"]: r["value"] for r in read_csv("data/parameters.csv")}
    item_name = p_raw["target_item"]
    ref_idx = int(float(p_raw["reference_disaster_index"]))

    inc_types = {r["disasterType"]: 1 for r in read_csv("data/disasterTypeSelection.csv") if r["include"].strip() == "1"}
    dis_rows = read_csv("data/disasters.csv")
    tot_aff = {}
    first_loc = {}
    for r in dis_rows:
        if r["Type"] in inc_types and r["TotAffected"].strip() != "":
            did = r["DisasterID"]
            tot_aff[did] = tot_aff.get(did, 0.0) + float(r["TotAffected"])
            if did not in first_loc:
                first_loc[did] = r["gglAddress"]
    K_ids = sorted(tot_aff.keys())
    ref_loc = first_loc[K_ids[ref_idx]]

    dmap = {r["gglAddressAsciiMapFrom"]: r["gglAddressAsciiMapTo"] for r in read_csv("data/depotMapping.csv")}
    inv_map = {}
    for r in read_csv("data/actual.csv"):
        if r["ItemName"] == item_name:
            addr = dmap.get(r["gglAddress"], r["gglAddress"])
            inv_map[addr] = inv_map.get(addr, 0.0) + float(r["Total"])
    W_addrs = sorted(inv_map.keys())
    w_set = {a: 1 for a in W_addrs}
    stock = [inv_map[a] for a in W_addrs]
    tot_stock = sum(stock)

    dm_rows = read_csv_rows("data/distanceMatrix.csv")[1:]
    filt = [(r[0], idx, float(r[12])) for idx, r in enumerate(dm_rows) if r[3] in w_set and r[9] == ref_loc]
    filt_sorted = sorted(filt)
    tau = [t for (_, _, t) in filt_sorted]

    n = len(W_addrs)
    m = len(K_ids)
    dem = [min(tot_aff[did], tot_stock) for did in K_ids]
    prob = 1.0 / m

    V = [{"name": f"y[{k},{i}]", "type": "continuous", "lb": 0, "ub": None} for k in range(m) for i in range(n)]
    obj = {f"y[{k},{i}]": prob * tau[i] for k in range(m) for i in range(n)}

    C = []
    for k in range(m):
        C.append({"name": f"demand[{k}]", "coefficients": {f"y[{k},{i}]": 1 for i in range(n)}, "sense": "=", "rhs": dem[k]})
        for i in range(n):
            C.append({"name": f"stock[{k},{i}]", "coefficients": {f"y[{k},{i}]": 1}, "sense": "<=", "rhs": stock[i]})

    return {"variables": V, "objective": {"sense": "min", "coefficients": obj, "constant": 0}, "constraints": C}
