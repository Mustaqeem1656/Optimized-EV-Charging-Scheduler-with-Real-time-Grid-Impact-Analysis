import streamlit as st
from components.sidebar import render_sidebar
from components.grid_impact import render_grid_impact
from components.ev_manager import render_ev_manager
from components.comparison import render_comparison
from components.ai_insights import render_ai_insights
from utils.session import init_session_state
from utils.styles import inject_styles

st.set_page_config(page_title="EV GridGuard", page_icon="⚡", layout="wide")

inject_styles()
init_session_state()

col_logo, col_title, col_status = st.columns([1, 5, 2])
with col_logo:
    st.markdown("## ⚡")
with col_title:
    st.markdown(
        "<h1 style='margin:0;padding-top:8px;font-size:2rem;font-weight:700;"
        "background:linear-gradient(135deg,#00c4ff,#00ff88);-webkit-background-clip:text;"
        "-webkit-text-fill-color:transparent;'>EV GridGuard</h1>"
        "<p style='margin:0;color:#8b9ab5;font-size:0.85rem;'>Smart EV Charging Simulator & Grid Optimizer</p>",
        unsafe_allow_html=True)
with col_status:
    xfmr = st.session_state.transformer
    load_pct = st.session_state.get("current_load_pct", 0)
    colour = "#00ff88" if load_pct < 70 else "#ffd700" if load_pct < 90 else "#ff4d6d"
    st.markdown(
        f"<div style='text-align:right;padding-top:8px;'>"
        f"<span style='font-size:0.75rem;color:#8b9ab5;'>TRANSFORMER</span><br>"
        f"<span style='font-size:1.4rem;font-weight:700;color:{colour};'>{load_pct:.1f}%</span>"
        f"<span style='color:#8b9ab5;font-size:0.75rem;'> / {xfmr['kva']} kVA</span>"
        f"</div>", unsafe_allow_html=True)

st.divider()
render_sidebar()

tab1, tab2, tab3, tab4 = st.tabs(
    ["🔌 EV Manager", "📊 Grid Impact", "⚖️ Before vs After", "🤖 AI Insights"])

with tab1:
    render_ev_manager()
with tab2:
    render_grid_impact()
with tab3:
    render_comparison()
with tab4:
    render_ai_insights()