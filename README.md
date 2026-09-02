Optimized-EV-Charging-Scheduler-with-Real-time-Grid-Impact-Analysis

Simulates how EV charging demand affects the power grid and figures out smarter schedules to avoid overload, instead of everyone charging at once and hammering the system. Streamlit for the interface, Plotly for visuals, PuLP handling the optimization math underneath.

Overview

A smart EV charging simulator and grid optimizer that models real-time grid load impact from EV charging demand, and computes optimized charging schedules to reduce strain on the grid.

Tech Stack
Python
Streamlit — interactive UI
Plotly — visualizations
PuLP — optimization / linear programming
Features
Multi-feature EV load detection engine simulating realistic charging demand patterns
Real-time grid impact visualization
Optimization engine for computing schedules that minimize peak grid load
Setup
bash
python -m venv venv
venv\Scripts\activate      # Windows
pip install -r requirements.txt
streamlit run app.py

Requires Python 3.11.15.

Status

Core simulation and optimization pipeline working locally. Actively being refined.
