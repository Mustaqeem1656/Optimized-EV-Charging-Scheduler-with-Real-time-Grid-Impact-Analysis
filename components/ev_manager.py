import streamlit as st
import numpy as np
from data.mock_data import EV_CHARGERS, EV_MODELS, generate_random_evs, compute_uncontrolled_load, compute_transformer_metrics
from utils.detector import detect_load, batch_detect, get_detection_summary

def render_ev_manager():
    st.markdown('<div class="section-header">🔌 EV Fleet Manager</div>', unsafe_allow_html=True)
    col_add, col_fleet = st.columns([1, 1], gap="large")

    with col_add:
        st.markdown("**➕ Plug In a New Load**")
        model_names = [m["name"] for m in EV_MODELS]
        sel_model = st.selectbox("EV Model", model_names)
        model_data = next(m for m in EV_MODELS if m["name"] == sel_model)
        energy_needed = st.number_input("Energy Needed (kWh)",
            min_value=0.5, max_value=float(model_data["battery_kwh"]),
            value=min(25.0, model_data["battery_kwh"] * 0.7), step=0.5)
        col_a, col_d = st.columns(2)
        with col_a:
            arrival_h = st.selectbox("Arrival Hour", options=list(range(0, 24)),
                index=18, format_func=lambda h: f"{h:02d}:00")
        with col_d:
            departure_h = st.selectbox("Departure Hour", options=list(range(1, 25)),
                index=22, format_func=lambda h: f"{h:02d}:00")
        charger_labels = [c["label"] for c in EV_CHARGERS]
        charger_idx = st.selectbox("Charger Type", range(len(charger_labels)),
                                    format_func=lambda i: charger_labels[i], index=1)
        charger = EV_CHARGERS[charger_idx]
        load_pattern = st.selectbox("Load Pattern", ["flat", "spiky", "cycling"],
                                     help="Flat = EV, Spiky = appliance, Cycling = AC")
        daily_repeat = st.toggle("Plugs in daily", value=True)

        duration_h = max(departure_h - arrival_h, 0.5)
        detection = detect_load(
            power_kw=charger["power_kw"],
            energy_kwh=energy_needed,
            duration_h=duration_h,
            arrival_h=arrival_h,
            load_pattern=load_pattern,
            daily_repeat=daily_repeat,
        )

        st.markdown("**🔍 Detection Result**")
        conf = detection["confidence_pct"]
        cls  = detection["classification"]
        colour = "#00ff88" if conf >= 80 else "#ffd700" if conf >= 50 else "#ff4d6d"
        icon = "🚗" if cls == "4-Wheeler EV" else "🛵" if cls == "2-Wheeler EV" else "🏠"
        st.markdown(
            f'<div style="background:#0d1220;border:1px solid #1e2a3a;border-left:3px solid {colour};'
            f'border-radius:8px;padding:12px 16px;margin:8px 0;">'
            f'<div style="font-size:1.1rem;font-weight:700;color:{colour};">{icon} {cls}</div>'
            f'<div style="margin:6px 0;">'
            f'<div style="background:#1e2a3a;border-radius:4px;height:8px;width:100%;">'
            f'<div style="background:{colour};border-radius:4px;height:8px;width:{conf}%;"></div>'
            f'</div>'
            f'<div style="font-size:0.78rem;color:#8b9ab5;margin-top:4px;">Confidence: {conf:.0f}%</div>'
            f'</div>'
            f'<div style="font-size:0.8rem;color:#8b9ab5;">{detection["recommendation"]}</div>'
            f'</div>',
            unsafe_allow_html=True)

        with st.expander("📊 Score Breakdown"):
            breakdown = detection["breakdown"]
            for key, val in breakdown.items():
                if key == "total":
                    continue
                max_val = {"power":25,"energy":25,"duration":20,"pattern":15,"time":10,"repetition":5}.get(key, 10)
                pct = int(val / max_val * 100) if max_val > 0 else 0
                bar_colour = "#00ff88" if pct >= 80 else "#ffd700" if pct >= 40 else "#ff4d6d"
                st.markdown(
                    f'<div style="margin:4px 0;">'
                    f'<div style="display:flex;justify-content:space-between;font-size:0.78rem;color:#8b9ab5;">'
                    f'<span>{key.title()}</span><span>{val}/{max_val}</span></div>'
                    f'<div style="background:#1e2a3a;border-radius:4px;height:5px;">'
                    f'<div style="background:{bar_colour};border-radius:4px;height:5px;width:{pct}%;"></div>'
                    f'</div></div>',
                    unsafe_allow_html=True)

        window = max(departure_h - arrival_h, 0)
        max_deliverable = window * charger["power_kw"]
        feasible = max_deliverable >= energy_needed
        if not feasible:
            st.markdown(f'<div class="alert-warning">⚠️ Only {max_deliverable:.1f} kWh deliverable in {window}h.</div>',
                unsafe_allow_html=True)

        btn_label = "🔌 Add to Schedule" if detection["schedule_eligible"] else "➕ Add Anyway"
        if st.button(btn_label, use_container_width=True, disabled=not feasible):
            ev_id = len(st.session_state.ev_queue) + 1
            st.session_state.ev_queue.append({
                "id": ev_id,
                "name": f"{sel_model} #{ev_id}",
                "energy_kwh": energy_needed,
                "arrival_h": arrival_h,
                "departure_h": departure_h,
                "power_kw": charger["power_kw"],
                "detection": detection,
            })
            _update_peak_load()
            st.success(f"✅ {cls} added to queue!")
            st.rerun()

        st.divider()
        st.markdown("**⚡ Quick Scenarios**")
        col_s1, col_s2 = st.columns(2)
        with col_s1:
            if st.button("🚗 Evening Rush (8 EVs)", use_container_width=True):
                st.session_state.ev_queue = generate_random_evs(8, seed=42)
                _update_peak_load()
                st.rerun()
        with col_s2:
            if st.button("🌃 Night Peak (15 EVs)", use_container_width=True):
                st.session_state.ev_queue = generate_random_evs(15, seed=99)
                _update_peak_load()
                st.rerun()
        if st.button("🗑️ Clear All", use_container_width=True):
            st.session_state.ev_queue = []
            st.session_state.current_load_pct = 0.0
            st.session_state.optimized_schedule = None
            st.rerun()

    with col_fleet:
        evs = st.session_state.ev_queue
        st.markdown(f"**🚗 Queued Loads ({len(evs)} devices)**")
        if not evs:
            st.markdown(
                '<div style="text-align:center;padding:40px;color:#8b9ab5;'
                'border:1px dashed #1e2a3a;border-radius:8px;">🔋 No loads detected yet</div>',
                unsafe_allow_html=True)
        else:
            results = batch_detect(evs)
            summary = get_detection_summary(results)
            m1, m2, m3, m4 = st.columns(4)
            m1.metric("4-Wheeler EVs", summary["four_wheelers"])
            m2.metric("2-Wheeler EVs", summary["two_wheelers"])
            m3.metric("Appliances", summary["appliances"])
            m4.metric("Avg Confidence", f"{summary['avg_confidence']}%")
            st.markdown("")
            for ev in evs:
                det = ev.get("detection") or detect_load(
                    power_kw=ev["power_kw"],
                    energy_kwh=ev["energy_kwh"],
                    duration_h=ev["departure_h"] - ev["arrival_h"],
                    arrival_h=ev["arrival_h"],
                )
                cls = det["classification"]
                conf = det["confidence_pct"]
                icon = "🚗" if cls == "4-Wheeler EV" else "🛵" if cls == "2-Wheeler EV" else "🏠"
                colour = "#00ff88" if conf >= 80 else "#ffd700" if conf >= 50 else "#ff4d6d"
                risk_badge = {"high": "🔴 High Risk", "medium": "🟡 Medium", "low": "🟢 Low"}[det["risk_level"]]
                slack = max(0, (ev["departure_h"] - ev["arrival_h"]) - ev["energy_kwh"] / ev["power_kw"])
                st.markdown(
                    f'<div class="ev-card">'
                    f'<div class="ev-title">{icon} {ev["name"]} '
                    f'<span style="font-size:0.72rem;color:{colour};font-weight:600;">'
                    f'[{cls} — {conf:.0f}%]</span></div>'
                    f'<div class="ev-meta">'
                    f'⚡ {ev["energy_kwh"]} kWh | '
                    f'🔌 {ev["power_kw"]} kW | '
                    f'🕐 {ev["arrival_h"]:02d}:00 → {ev["departure_h"]:02d}:00 | '
                    f'⏱️ {slack:.1f}h slack | {risk_badge}'
                    f'</div></div>',
                    unsafe_allow_html=True)

def _update_peak_load():
    evs = st.session_state.ev_queue
    if not evs:
        st.session_state.current_load_pct = 0.0
        return
    base = st.session_state.base_load
    unc_load = compute_uncontrolled_load(base, evs)
    metrics = compute_transformer_metrics(unc_load, st.session_state.transformer)
    st.session_state.current_load_pct = metrics["peak_loading_pct"]