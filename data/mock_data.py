import numpy as np
import random

TRANSFORMERS = [
    {"kva": 25,  "max_kw": 20,   "label": "25 kVA  (Rural feeder)"},
    {"kva": 63,  "max_kw": 50.4, "label": "63 kVA  (Small colony)"},
    {"kva": 100, "max_kw": 80,   "label": "100 kVA (Residential block)"},
    {"kva": 250, "max_kw": 200,  "label": "250 kVA (Township feeder)"},
]

def get_default_transformers():
    return TRANSFORMERS

_BASE_PER_HOME = np.array([
    0.30, 0.28, 0.26, 0.25, 0.25, 0.27,
    0.45, 0.80, 1.10, 0.90, 0.70, 0.65,
    0.60, 0.55, 0.52, 0.50, 0.52, 0.60,
    1.20, 1.40, 1.30, 1.10, 0.85, 0.55,
])

def get_base_load_profile(num_homes, seed=42):
    rng = np.random.default_rng(seed)
    noise = rng.normal(1.0, 0.06, 24)
    return _BASE_PER_HOME * num_homes * noise

_SOLAR_PU = np.array([
    0, 0, 0, 0, 0, 0,
    0.02, 0.12, 0.35, 0.58, 0.78, 0.88,
    0.92, 0.88, 0.80, 0.65, 0.42, 0.15,
    0.02, 0, 0, 0, 0, 0,
])

def get_solar_profile(installed_kwp):
    return _SOLAR_PU * installed_kwp

TOU_TARIFF = np.array([
    3.5, 3.5, 3.5, 3.5, 3.5, 3.5,
    5.0, 7.5, 9.0, 7.5, 5.5, 5.0,
    4.5, 4.5, 4.5, 4.5, 5.0, 6.0,
    9.5, 11.0, 10.0, 8.0, 6.0, 4.5,
])

EV_CHARGERS = [
    {"power_kw": 3.3,  "label": "3.3 kW  (Slow / Home)"},
    {"power_kw": 7.4,  "label": "7.4 kW  (Standard AC)"},
    {"power_kw": 11.0, "label": "11 kW   (Fast AC)"},
    {"power_kw": 22.0, "label": "22 kW   (Semi-fast AC)"},
]

EV_MODELS = [
    {"name": "Tata Nexon EV",   "battery_kwh": 40.5},
    {"name": "MG ZS EV",        "battery_kwh": 50.3},
    {"name": "Hyundai Ioniq 5", "battery_kwh": 72.6},
    {"name": "Tata Punch EV",   "battery_kwh": 25.0},
    {"name": "BYD Atto 3",      "battery_kwh": 60.5},
    {"name": "Mahindra BE6",    "battery_kwh": 79.0},
    {"name": "Generic 2W EV",   "battery_kwh": 3.0},
    {"name": "Generic 3W EV",   "battery_kwh": 7.5},
]

def generate_random_evs(n, seed=7):
    rng = random.Random(seed)
    evs = []
    for i in range(n):
        model = rng.choice(EV_MODELS)
        energy = round(rng.uniform(0.4, 0.95) * model["battery_kwh"], 1)
        arrival = rng.randint(17, 22)
        departure = rng.randint(arrival + 2, 23) if arrival < 21 else 23
        charger = rng.choice(EV_CHARGERS[:3])
        evs.append({
            "id": i + 1,
            "name": f"{model['name']} #{i+1}",
            "energy_kwh": energy,
            "arrival_h": arrival,
            "departure_h": departure,
            "power_kw": charger["power_kw"],
        })
    return evs

def compute_uncontrolled_load(base_load, evs):
    load = base_load.copy()
    for ev in evs:
        hours_needed = int(np.ceil(ev["energy_kwh"] / ev["power_kw"]))
        start = ev["arrival_h"]
        end = min(start + hours_needed, 24)
        load[start:end] += ev["power_kw"]
    return load

def compute_transformer_metrics(load_kw, xfmr):
    cap = xfmr["max_kw"]
    loading_pct = (load_kw / cap) * 100
    v_drop_pct = np.clip((loading_pct - 80) * 0.15, 0, 15)
    voltage_pu = np.clip(1.0 - v_drop_pct / 100, 0.85, 1.05)
    thd = np.clip(3.0 + loading_pct * 0.08, 3.0, 25.0)
    temp_rise = np.clip(loading_pct * 0.4, 0, 60)
    transformer_temp = 35 + temp_rise
    return {
        "loading_pct": loading_pct,
        "voltage_pu": voltage_pu,
        "thd": thd,
        "transformer_temp": transformer_temp,
        "peak_load_kw": float(np.max(load_kw)),
        "peak_loading_pct": float(np.max(loading_pct)),
        "hours_overloaded": int(np.sum(loading_pct > 100)),
        "hours_warning": int(np.sum((loading_pct > 80) & (loading_pct <= 100))),
    }