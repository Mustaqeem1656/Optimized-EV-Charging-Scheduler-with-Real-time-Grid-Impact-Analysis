import streamlit as st
import numpy as np
from data.mock_data import compute_uncontrolled_load, compute_transformer_metrics, TOU_TARIFF
from utils.optimizer import optimize_lp, optimize_greedy, compute_cost_savings
from utils.charts import (load_curve_chart, loading_chart, voltage_chart,
                           thd_chart, temperature_chart, ev_schedule_chart)

def render_grid_impact():
    evs = st.session_state.ev_queue
    base = st.session_state.base_load
    xfmr = st.session_state.transformer
    solar = st.session_state.get("solar_profile")

    if not evs:
        st.info("👆 Add EVs in the EV Manager tab first.")
        return

    col_btn, col_method = st.columns([2, 1])
    with col_method:
        method = st.radio("Algorithm", ["LP (PuLP)", "Greedy"], horizontal=True, index=1)
    with col_btn:
        run_btn = st.button("🚀 Run Smart Optimizer", use_container_width=True, type="primary")

    if run_btn or st.session_state.get("optimized_schedule"):
        if run_btn:
            with st.spinner("Optimizing charging schedule…"):
                tou = TOU_TARIFF if st.session_state.tou_enabled else np.ones(24) * 5.0
                if "LP" in method:
                    result = optimize_lp(evs, base, xfmr, tou, solar)
                else:
                    result = optimize_greedy(evs, base, xfmr, tou, solar)
            st.session_state.optimized_schedule = result
            st.success(f"✅ Optimization complete — {result['status']}")

        result = st.session_state.optimized_schedule
        smart_load = result["smart_total_load"]
        unc_load = compute_uncontrolled_load(base, evs)
        solar_arr = solar if solar is not None else np.zeros(24)
        net_base = np.clip(base - solar_arr, 0, None)
        unc_load_net = compute_uncontrolled_load(net_base, evs)
        metrics_unc = compute_transformer_metrics(unc_load_net, xfmr)
        metrics_smt = compute_transformer_metrics(smart_load, xfmr)
        st.session_state.current_load_pct = metrics_smt["peak_loading_pct"]

        st.markdown('<div class="section-header">📊 Key Performance Indicators</div>',
                    unsafe_allow_html=True)
        k1, k2, k3, k4, k5 = st.columns(5)
        _kpi(k1, "Peak Reduction", f"{result['peak_reduction_kw']:.1f} kW", "#00ff88")
        _kpi(k2, "Uncontrolled Peak", f"{metrics_unc['peak_loading_pct']:.0f}%",
             "#ff4d6d" if metrics_unc["peak_loading_pct"] > 100 else "#ffd700")
        _kpi(k3, "Smart Peak", f"{metrics_smt['peak_loading_pct']:.0f}%",
             "#00ff88" if metrics_smt["peak_loading_pct"] < 80 else "#ffd700")
        _kpi(k4, "Hours Overloaded",
             f"{metrics_unc['hours_overloaded']}h→{metrics_smt['hours_overloaded']}h", "#ffd700")
        tou = TOU_TARIFF if st.session_state.tou_enabled else np.ones(24) * 5.0
        ev_unc = np.clip(unc_load_net - net_base, 0, None)
        ev_smt = np.clip(smart_load - net_base, 0, None)
        cost = compute_cost_savings(ev_smt, ev_unc, tou)
        _kpi(k5, "Cost Saving", f"₹{cost['savings_inr']:.0f}/day", "#00ff88")

        if metrics_unc["peak_loading_pct"] > 100:
            st.markdown(
                f'<div class="alert-danger">🔴 OVERLOAD: Transformer at {metrics_unc["peak_loading_pct"]:.1f}%!</div>',
                unsafe_allow_html=True)
        if metrics_smt["peak_loading_pct"] < 80:
            st.markdown(
                '<div class="alert-success">🟢 SAFE: Smart charging keeps transformer below 80%.</div>',
                unsafe_allow_html=True)
        elif metrics_smt["peak_loading_pct"] < 100:
            st.markdown(
                f'<div class="alert-warning">🟡 WARNING: Smart schedule at {metrics_smt["peak_loading_pct"]:.1f}%.</div>',
                unsafe_allow_html=True)

        st.divider()
        st.plotly_chart(load_curve_chart(base, unc_load_net, smart_load, xfmr["max_kw"], solar),
                        use_container_width=True)
        col_l, col_v = st.columns(2)
        with col_l:
            st.plotly_chart(loading_chart(metrics_unc["loading_pct"], metrics_smt["loading_pct"]),
                            use_container_width=True)
        with col_v:
            st.plotly_chart(voltage_chart(metrics_unc["voltage_pu"], metrics_smt["voltage_pu"]),
                            use_container_width=True)
        col_t, col_tp = st.columns(2)
        with col_t:
            st.plotly_chart(thd_chart(metrics_unc["thd"], metrics_smt["thd"]),
                            use_container_width=True)
        with col_tp:
            st.plotly_chart(temperature_chart(metrics_unc["transformer_temp"], metrics_smt["transformer_temp"]),
                            use_container_width=True)
        st.divider()
        st.plotly_chart(ev_schedule_chart(evs, result["schedule"]), use_container_width=True)
        st.session_state._metrics_unc = metrics_unc
        st.session_state._metrics_smt = metrics_smt
        st.session_state._unc_load = unc_load_net
        st.session_state._smart_load = smart_load
        st.session_state._cost = cost
    else:
        st.info("Click Run Smart Optimizer to compute the optimal charging schedule.")

def _kpi(col, label, value, colour):
    with col:
        st.markdown(
            f'<div class="metric-card"><div class="label">{label}</div>'
            f'<div class="value" style="color:{colour};">{value}</div></div>',
            unsafe_allow_html=True)