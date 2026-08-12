import streamlit as st
from data.mock_data import get_default_transformers, get_base_load_profile, get_solar_profile

def render_sidebar():
    with st.sidebar:
        st.markdown('<div class="section-header">⚡ Grid Configuration</div>', unsafe_allow_html=True)
        xfmr_options = get_default_transformers()
        labels = [x["label"] for x in xfmr_options]
        xfmr_idx = st.selectbox("Transformer", range(len(labels)),
                                 format_func=lambda i: labels[i], index=1)
        st.session_state.transformer = xfmr_options[xfmr_idx]
        st.divider()
        st.markdown('<div class="section-header">🏘️ Community Setup</div>', unsafe_allow_html=True)
        num_homes = st.slider("Number of Homes", 5, 100, st.session_state.num_homes)
        if num_homes != st.session_state.num_homes:
            st.session_state.num_homes = num_homes
            st.session_state.base_load = get_base_load_profile(num_homes)
        ev_pen = st.slider("EV Penetration (%)", 5, 100, st.session_state.ev_penetration)
        st.session_state.ev_penetration = ev_pen
        num_evs_est = int(num_homes * ev_pen / 100)
        st.caption(f"≈ {num_evs_est} EVs in community")
        st.divider()
        st.markdown('<div class="section-header">☀️ Solar & Tariff</div>', unsafe_allow_html=True)
        solar_on = st.toggle("Enable Rooftop Solar", st.session_state.solar_enabled)
        st.session_state.solar_enabled = solar_on
        if solar_on:
            kwp = st.slider("Installed Capacity (kWp)", 5, 200, 50)
            st.session_state.solar_kwp = kwp
            st.session_state.solar_profile = get_solar_profile(kwp)
        else:
            st.session_state.solar_profile = None
        tou_on = st.toggle("Time-of-Use Tariff", st.session_state.tou_enabled)
        st.session_state.tou_enabled = tou_on
        st.divider()
        st.markdown('<div class="section-header">🔑 AI Insights</div>', unsafe_allow_html=True)
        api_key = st.text_input("Gemini API Key", type="password",
                                 value=st.session_state.gemini_api_key, placeholder="AIza...")
        st.session_state.gemini_api_key = api_key
        if not api_key:
            st.caption("💡 Add key for AI recommendations")
        st.divider()
        xfmr = st.session_state.transformer
        load_pct = st.session_state.get("current_load_pct", 0)
        colour = "#00ff88" if load_pct < 70 else "#ffd700" if load_pct < 90 else "#ff4d6d"
        st.markdown(
            f"<div style='text-align:center;padding:12px;background:#0a0e1a;"
            f"border-radius:8px;border:1px solid #1e2a3a;'>"
            f"<div style='font-size:0.72rem;color:#8b9ab5;text-transform:uppercase;'>Current Peak Load</div>"
            f"<div style='font-size:1.8rem;font-weight:700;color:{colour};'>{load_pct:.1f}%</div>"
            f"<div style='font-size:0.75rem;color:#8b9ab5;'>of {xfmr['kva']} kVA transformer</div>"
            f"</div>", unsafe_allow_html=True)