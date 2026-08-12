import streamlit as st
from utils.charts import radar_chart

def render_comparison():
    if "_metrics_unc" not in st.session_state:
        st.info("👆 Run the optimizer in Grid Impact tab first.")
        return

    mu = st.session_state._metrics_unc
    ms = st.session_state._metrics_smt
    cost = st.session_state._cost

    st.markdown('<div class="section-header">⚖️ Uncontrolled vs Smart Charging</div>',
                unsafe_allow_html=True)
    rows = [
        ("Peak Transformer Load", f"{mu['peak_loading_pct']:.1f}%", f"{ms['peak_loading_pct']:.1f}%"),
        ("Hours Overloaded", f"{mu['hours_overloaded']}h", f"{ms['hours_overloaded']}h"),
        ("Hours Warning", f"{mu['hours_warning']}h", f"{ms['hours_warning']}h"),
        ("Min Voltage (p.u.)", f"{mu['voltage_pu'].min():.3f}", f"{ms['voltage_pu'].min():.3f}"),
        ("Max THD (%)", f"{mu['thd'].max():.1f}%", f"{ms['thd'].max():.1f}%"),
        ("Peak Temp", f"{mu['transformer_temp'].max():.0f}°C", f"{ms['transformer_temp'].max():.0f}°C"),
        ("Charging Cost", f"₹{cost['uncontrolled_cost_inr']:.0f}", f"₹{cost['smart_cost_inr']:.0f}"),
    ]
    col_h1, col_h2, col_h3 = st.columns([2, 1, 1])
    col_h1.markdown("**Metric**")
    col_h2.markdown('<span style="color:#ff4d6d;font-weight:600;">🔴 Uncontrolled</span>', unsafe_allow_html=True)
    col_h3.markdown('<span style="color:#00c4ff;font-weight:600;">🟢 Smart</span>', unsafe_allow_html=True)
    st.divider()
    for metric, val_unc, val_smt in rows:
        c1, c2, c3 = st.columns([2, 1, 1])
        c1.markdown(f"<span style='color:#8b9ab5;font-size:0.88rem;'>{metric}</span>", unsafe_allow_html=True)
        c2.markdown(f"<span style='color:#ff4d6d;font-weight:600;'>{val_unc}</span>", unsafe_allow_html=True)
        c3.markdown(f"<span style='color:#00c4ff;font-weight:600;'>{val_smt}</span>", unsafe_allow_html=True)
    st.divider()
    col_s1, col_s2, col_s3 = st.columns(3)
    with col_s1:
        st.markdown(
            f'<div class="metric-card"><div class="label">Cost Savings</div>'
            f'<div class="value" style="color:#00ff88;">₹{cost["savings_inr"]:.0f}</div>'
            f'<div class="unit">{cost["savings_pct"]:.1f}% cheaper</div></div>',
            unsafe_allow_html=True)
    with col_s2:
        pr = st.session_state.optimized_schedule["peak_reduction_kw"]
        st.markdown(
            f'<div class="metric-card"><div class="label">Peak Shaved</div>'
            f'<div class="value" style="color:#00c4ff;">{pr:.1f} kW</div>'
            f'<div class="unit">transformer peak reduction</div></div>',
            unsafe_allow_html=True)
    with col_s3:
        life_ext = min(int(pr * 2), 40)
        st.markdown(
            f'<div class="metric-card"><div class="label">Life Extension</div>'
            f'<div class="value" style="color:#ffd700;">+{life_ext}%</div>'
            f'<div class="unit">transformer lifespan</div></div>',
            unsafe_allow_html=True)
    st.divider()
    st.plotly_chart(radar_chart(mu, ms), use_container_width=True)