import numpy as np

try:
    import pulp
    PULP_AVAILABLE = True
except ImportError:
    PULP_AVAILABLE = False

def optimize_lp(evs, base_load, xfmr, tou_tariff, solar=None):
    if not PULP_AVAILABLE:
        return optimize_greedy(evs, base_load, xfmr, tou_tariff, solar)
    H = 24
    n = len(evs)
    cap_kw = xfmr["max_kw"]
    net_base = base_load - (solar if solar is not None else np.zeros(H))
    net_base = np.clip(net_base, 0, None)
    prob = pulp.LpProblem("EV_Charging_Optimizer", pulp.LpMinimize)
    x = [[pulp.LpVariable(f"x_{i}_{t}", lowBound=0, upBound=evs[i]["power_kw"])
          for t in range(H)] for i in range(n)]
    peak = pulp.LpVariable("peak_kw", lowBound=0)
    prob += peak + 0.01 * pulp.lpSum(
        x[i][t] * tou_tariff[t] for i in range(n) for t in range(H))
    for t in range(H):
        ev_load_t = pulp.lpSum(x[i][t] for i in range(n))
        total_t = net_base[t] + ev_load_t
        prob += peak >= total_t
        prob += total_t <= cap_kw * 1.05
    for i, ev in enumerate(evs):
        arr, dep = ev["arrival_h"], ev["departure_h"]
        prob += pulp.lpSum(x[i][t] for t in range(arr, dep)) == ev["energy_kwh"]
        for t in range(H):
            if t < arr or t >= dep:
                prob += x[i][t] == 0
    prob.solve(pulp.PULP_CBC_CMD(msg=0, timeLimit=30))
    schedule = {}
    for i, ev in enumerate(evs):
        schedule[ev["id"]] = np.array([pulp.value(x[i][t]) or 0.0 for t in range(H)])
    smart_ev_load = np.sum(list(schedule.values()), axis=0)
    smart_total = net_base + smart_ev_load
    unc_ev = compute_uncontrolled_ev(evs, H)
    return {
        "status": pulp.LpStatus[prob.status],
        "schedule": schedule,
        "smart_total_load": smart_total,
        "peak_reduction_kw": float(np.max(net_base + unc_ev) - np.max(smart_total)),
    }

def optimize_greedy(evs, base_load, xfmr, tou_tariff, solar=None):
    H = 24
    cap_kw = xfmr["max_kw"]
    net_base = base_load - (solar if solar is not None else np.zeros(H))
    net_base = np.clip(net_base, 0, None)
    residual_cap = cap_kw - net_base.copy()
    schedule = {}
    sorted_evs = sorted(evs, key=lambda e: e["departure_h"] - e["arrival_h"])
    for ev in sorted_evs:
        arr, dep = ev["arrival_h"], ev["departure_h"]
        pwr = ev["power_kw"]
        remaining = ev["energy_kwh"]
        alloc = np.zeros(H)
        scores = np.full(H, np.inf)
        for t in range(arr, dep):
            if residual_cap[t] > 0:
                scores[t] = tou_tariff[t] + (net_base[t] / cap_kw) * 5
        for t in np.argsort(scores):
            if remaining <= 0:
                break
            if scores[t] == np.inf:
                continue
            give = min(pwr, residual_cap[t], remaining)
            alloc[t] = give
            residual_cap[t] -= give
            remaining -= give
        schedule[ev["id"]] = alloc
    smart_ev_load = np.sum(list(schedule.values()), axis=0)
    smart_total = net_base + smart_ev_load
    unc_ev = compute_uncontrolled_ev(evs, H)
    return {
        "status": "Greedy-OK",
        "schedule": schedule,
        "smart_total_load": smart_total,
        "peak_reduction_kw": float(np.max(net_base + unc_ev) - np.max(smart_total)),
    }

def compute_uncontrolled_ev(evs, H=24):
    ev_load = np.zeros(H)
    for ev in evs:
        hours = int(np.ceil(ev["energy_kwh"] / ev["power_kw"]))
        s, e = ev["arrival_h"], min(ev["arrival_h"] + hours, H)
        ev_load[s:e] += ev["power_kw"]
    return ev_load

def compute_cost_savings(smart_load, uncontrolled_load, tou_tariff):
    smart_cost = float(np.sum(smart_load * tou_tariff))
    unc_cost = float(np.sum(uncontrolled_load * tou_tariff))
    return {
        "smart_cost_inr": smart_cost,
        "uncontrolled_cost_inr": unc_cost,
        "savings_inr": unc_cost - smart_cost,
        "savings_pct": (unc_cost - smart_cost) / max(unc_cost, 1) * 100,
    }