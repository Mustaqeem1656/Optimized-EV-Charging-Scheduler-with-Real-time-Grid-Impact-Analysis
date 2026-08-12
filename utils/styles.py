import streamlit as st

_CSS = """
<style>
[data-testid="stAppViewContainer"] {
    background: #0a0e1a;
    color: #e2e8f0;
}
[data-testid="stSidebar"] {
    background: #0d1220;
    border-right: 1px solid #1e2a3a;
}
[data-testid="stSidebar"] * { color: #c8d6e8 !important; }
.stTabs [data-baseweb="tab-list"] {
    background: #0d1220;
    border-radius: 8px;
    padding: 4px;
    gap: 2px;
}
.stTabs [data-baseweb="tab"] {
    background: transparent;
    color: #8b9ab5;
    border-radius: 6px;
    padding: 6px 16px;
    font-size: 0.85rem;
    font-weight: 500;
}
.stTabs [aria-selected="true"] {
    background: #1a2744 !important;
    color: #00c4ff !important;
}
.metric-card {
    background: #0d1220;
    border: 1px solid #1e2a3a;
    border-radius: 12px;
    padding: 16px 20px;
    text-align: center;
}
.metric-card .label { font-size: 0.72rem; color: #8b9ab5; text-transform: uppercase; letter-spacing: 0.06em; margin-bottom: 4px; }
.metric-card .value { font-size: 2rem; font-weight: 700; }
.metric-card .unit  { font-size: 0.8rem; color: #8b9ab5; }
.pill-green  { background:#00ff8822; color:#00ff88; border:1px solid #00ff8844; border-radius:20px; padding:3px 12px; font-size:0.78rem; font-weight:600; display:inline-block; }
.pill-yellow { background:#ffd70022; color:#ffd700; border:1px solid #ffd70044; border-radius:20px; padding:3px 12px; font-size:0.78rem; font-weight:600; display:inline-block; }
.pill-red    { background:#ff4d6d22; color:#ff4d6d; border:1px solid #ff4d6d44; border-radius:20px; padding:3px 12px; font-size:0.78rem; font-weight:600; display:inline-block; }
.ev-card {
    background: #0d1220;
    border: 1px solid #1e2a3a;
    border-left: 3px solid #00c4ff;
    border-radius: 8px;
    padding: 12px 16px;
    margin-bottom: 10px;
    font-size: 0.85rem;
}
.ev-card .ev-title { font-weight: 600; color: #e2e8f0; margin-bottom: 4px; }
.ev-card .ev-meta  { color: #8b9ab5; font-size: 0.78rem; }
.alert-warning { background:#ffd70011; border:1px solid #ffd70033; border-radius:8px; padding:12px 16px; color:#ffd700; margin:8px 0; font-size:0.85rem; }
.alert-danger  { background:#ff4d6d11; border:1px solid #ff4d6d33; border-radius:8px; padding:12px 16px; color:#ff4d6d; margin:8px 0; font-size:0.85rem; }
.alert-success { background:#00ff8811; border:1px solid #00ff8833; border-radius:8px; padding:12px 16px; color:#00ff88; margin:8px 0; font-size:0.85rem; }
.stButton > button {
    background: linear-gradient(135deg, #00c4ff22, #00ff8811);
    border: 1px solid #00c4ff55;
    color: #00c4ff;
    border-radius: 8px;
    font-weight: 600;
}
.section-header {
    font-size: 0.75rem;
    font-weight: 700;
    letter-spacing: 0.08em;
    color: #00c4ff;
    text-transform: uppercase;
    margin-bottom: 12px;
    padding-bottom: 6px;
    border-bottom: 1px solid #1e2a3a;
}
hr { border-color: #1e2a3a !important; }
</style>
"""

def inject_styles():
    st.markdown(_CSS, unsafe_allow_html=True)