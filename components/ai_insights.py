import streamlit as st
import google.generativeai as genai

def render_ai_insights():
    st.markdown('<div class="section-header">🤖 AI Insights</div>', unsafe_allow_html=True)

    if "_metrics_unc" not in st.session_state:
        st.info("Run the optimizer in Grid Impact tab first.")
        return

    api_key = st.session_state.gemini_api_key
    if not api_key:
        st.warning("Add your Gemini API key in the sidebar to enable AI insights.")
        return

    mu = st.session_state._metrics_unc
    ms = st.session_state._metrics_smt
    cost = st.session_state._cost
    xfmr = st.session_state.transformer
    evs = st.session_state.ev_queue

    prompt = f"""
    You are an expert power systems engineer advising a DISCOM utility in India.

    Simulation results for a {xfmr['kva']} kVA distribution transformer:
    - Number of EVs: {len(evs)}
    - Uncontrolled peak load: {mu['peak_loading_pct']:.1f}% of capacity
    - Smart charging peak load: {ms['peak_loading_pct']:.1f}% of capacity
    - Hours overloaded uncontrolled: {mu['hours_overloaded']}
    - Hours overloaded smart: {ms['hours_overloaded']}
    - Min voltage uncontrolled: {mu['voltage_pu'].min():.3f} p.u.
    - Cost savings: INR {cost['savings_inr']:.0f} per day
    - Peak reduction: {st.session_state.optimized_schedule['peak_reduction_kw']:.1f} kW

    Provide:
    1. A plain English summary of the grid situation (2-3 sentences)
    2. Top 3 risks if uncontrolled charging continues
    3. Top 3 recommendations for the DISCOM engineer
    4. One infrastructure upgrade suggestion
    Keep it practical and concise.
    """

    if st.button("🤖 Generate AI Analysis", type="primary", use_container_width=True):
        with st.spinner("Analysing with Gemini..."):
            try:
                genai.configure(api_key=api_key)
                model = genai.GenerativeModel("gemini-1.5-flash")
                response = model.generate_content(prompt)
                st.markdown(response.text)
            except Exception as e:
                st.error(f"Gemini API error: {e}")