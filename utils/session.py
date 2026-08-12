import streamlit as st
from data.mock_data import get_default_transformers, get_base_load_profile

def init_session_state():
    if "transformer" not in st.session_state:
        st.session_state.transformer = get_default_transformers()[1]
    if "ev_queue" not in st.session_state:
        st.session_state.ev_queue = []
    if "num_homes" not in st.session_state:
        st.session_state.num_homes = 20
    if "ev_penetration" not in st.session_state:
        st.session_state.ev_penetration = 40
    if "solar_enabled" not in st.session_state:
        st.session_state.solar_enabled = False
    if "tou_enabled" not in st.session_state:
        st.session_state.tou_enabled = True
    if "base_load" not in st.session_state:
        st.session_state.base_load = get_base_load_profile(st.session_state.num_homes)
    if "current_load_pct" not in st.session_state:
        st.session_state.current_load_pct = 0.0
    if "optimized_schedule" not in st.session_state:
        st.session_state.optimized_schedule = None
    if "gemini_api_key" not in st.session_state:
        st.session_state.gemini_api_key = ""
    if "simulation_run" not in st.session_state:
        st.session_state.simulation_run = False