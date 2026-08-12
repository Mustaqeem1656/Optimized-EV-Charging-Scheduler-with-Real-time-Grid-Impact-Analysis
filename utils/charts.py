import numpy as np
import plotly.graph_objects as go

BG = "rgba(0,0,0,0)"
PAPER_BG = "#0d1220"
GRID_CLR = "#1e2a3a"
TEXT_CLR = "#8b9ab5"
FONT = dict(family="monospace", color=TEXT_CLR, size=11)
HOURS = list(range(24))
HOUR_LABELS = [f"{h:02d}:00" for h in HOURS]
_LAYOUT_BASE = dict(
    paper_bgcolor=PAPER_BG, plot_bgcolor=BG, font=FONT,
    margin=dict(l=50, r=20, t=40, b=40),
    xaxis=dict(gridcolor=GRID_CLR, zerolinecolor=GRID_CLR, color=TEXT_CLR),
    yaxis=dict(gridcolor=GRID_CLR, zerolinecolor=GRID_CLR, color=TEXT_CLR),
    legend=dict(bgcolor="rgba(0,0,0,0)", font=dict(color=TEXT_CLR, size=10)),
    hovermode="x unified",
)

def _base_layout(**overrides):
    layout = {**_LAYOUT_BASE}
    layout.update(overrides)
    return layout

def load_curve_chart(base_load, uncontrolled_load, smart_load, xfmr_kw, solar=None):
    fig = go.Figure()
    if solar is not None:
        fig.add_trace(go.Scatter(x=HOUR_LABELS, y=solar, name="Solar Gen",
            fill="tozeroy", fillcolor="rgba(0,255,136,0.08)",
            line=dict(color="#00ff88", width=1.5, dash="dot")))
    fig.add_trace(go.Scatter(x=HOUR_LABELS, y=base_load, name="Base Load",
        line=dict(color="#4a6fa5", width=1.5),
        fill="tozeroy", fillcolor="rgba(74,111,165,0.10)"))
    fig.add_trace(go.Scatter(x=HOUR_LABELS, y=uncontrolled_load, name="Uncontrolled",
        line=dict(color="#ff4d6d", width=2, dash="dash")))
    fig.add_trace(go.Scatter(x=HOUR_LABELS, y=smart_load, name="Smart Charging",
        line=dict(color="#00c4ff", width=2.5),
        fill="tozeroy", fillcolor="rgba(0,196,255,0.07)"))
    fig.add_hline(y=xfmr_kw, line_dash="dot", line_color="#ffd700", line_width=1.5,
        annotation_text=f"Limit {xfmr_kw} kW",
        annotation_font_color="#ffd700", annotation_font_size=10)
    fig.update_layout(**_base_layout(title="24-Hour Load Profile", height=340),
        yaxis_title="Load (kW)", xaxis_title="Hour")
    return fig

def loading_chart(loading_pct_unc, loading_pct_smart):
    fig = go.Figure()
    fig.add_trace(go.Bar(x=HOUR_LABELS, y=loading_pct_unc, name="Uncontrolled",
        marker_color=["#ff4d6d" if v > 100 else "#ffd700" if v > 80 else "#4a6fa5"
                      for v in loading_pct_unc], opacity=0.6))
    fig.add_trace(go.Scatter(x=HOUR_LABELS, y=loading_pct_smart, name="Smart",
        line=dict(color="#00c4ff", width=2.5), mode="lines+markers",
        marker=dict(size=5)))
    fig.add_hline(y=100, line_dash="dot", line_color="#ff4d6d",
        annotation_text="100% Overload", annotation_font_color="#ff4d6d", annotation_font_size=10)
    fig.add_hline(y=80, line_dash="dot", line_color="#ffd700",
        annotation_text="80% Warning", annotation_font_color="#ffd700", annotation_font_size=10)
    fig.update_layout(**_base_layout(title="Transformer Loading (%)", height=280),
        yaxis_title="Loading (%)", xaxis_title="Hour", barmode="overlay")
    return fig

def voltage_chart(voltage_unc, voltage_smart):
    fig = go.Figure()
    fig.add_hrect(y0=0.94, y1=1.06, fillcolor="rgba(0,255,136,0.04)", line_width=0,
        annotation_text="Normal band", annotation_font_size=9, annotation_font_color="#00ff88")
    fig.add_trace(go.Scatter(x=HOUR_LABELS, y=voltage_unc, name="Uncontrolled",
        line=dict(color="#ff4d6d", width=2, dash="dash")))
    fig.add_trace(go.Scatter(x=HOUR_LABELS, y=voltage_smart, name="Smart",
        line=dict(color="#00c4ff", width=2.5)))
    fig.update_layout(**_base_layout(title="Voltage Profile (p.u.)", height=260),
        yaxis_title="Voltage (p.u.)", xaxis_title="Hour",
        yaxis=dict(range=[0.84, 1.07], gridcolor=GRID_CLR, color=TEXT_CLR))
    return fig

def thd_chart(thd_unc, thd_smart):
    fig = go.Figure()
    fig.add_hline(y=8, line_dash="dot", line_color="#ffd700",
        annotation_text="IEEE limit 8%", annotation_font_size=9, annotation_font_color="#ffd700")
    fig.add_trace(go.Scatter(x=HOUR_LABELS, y=thd_unc, name="Uncontrolled",
        fill="tozeroy", fillcolor="rgba(255,77,109,0.10)",
        line=dict(color="#ff4d6d", width=2)))
    fig.add_trace(go.Scatter(x=HOUR_LABELS, y=thd_smart, name="Smart",
        line=dict(color="#00c4ff", width=2)))
    fig.update_layout(**_base_layout(title="Estimated THD (%)", height=240),
        yaxis_title="THD (%)", xaxis_title="Hour")
    return fig

def temperature_chart(temp_unc, temp_smart):
    fig = go.Figure()
    fig.add_hline(y=95, line_dash="dot", line_color="#ff4d6d",
        annotation_text="Critical 95C", annotation_font_size=9, annotation_font_color="#ff4d6d")
    fig.add_trace(go.Scatter(x=HOUR_LABELS, y=temp_unc, name="Uncontrolled",
        line=dict(color="#ff4d6d", width=2, dash="dash"),
        fill="tozeroy", fillcolor="rgba(255,77,109,0.08)"))
    fig.add_trace(go.Scatter(x=HOUR_LABELS, y=temp_smart, name="Smart",
        line=dict(color="#00c4ff", width=2)))
    fig.update_layout(**_base_layout(title="Transformer Temperature (C)", height=240),
        yaxis_title="Temp (C)", xaxis_title="Hour")
    return fig

def ev_schedule_chart(evs, schedule):
    fig = go.Figure()
    colours = ["#00c4ff","#00ff88","#ffd700","#ff6b9d","#c77dff","#ff9f43","#54a0ff","#5f27cd"]
    for idx, ev in enumerate(evs):
        col = colours[idx % len(colours)]
        alloc = schedule.get(ev["id"], np.zeros(24))
        active_hours = np.where(alloc > 0)[0]
        if len(active_hours) == 0:
            continue
        for t in active_hours:
            fig.add_trace(go.Bar(x=[alloc[t]], y=[ev["name"]], base=[t],
                orientation="h", marker_color=col, marker_opacity=0.8,
                showlegend=(t == active_hours[0]), name=ev["name"],
                hovertemplate=f"{ev['name']}<br>Hour {t}:00<br>{alloc[t]:.1f} kW<extra></extra>"))
    fig.update_layout(**_base_layout(title="Smart Charging Schedule",
        height=max(250, len(evs)*38+80)),
        xaxis_title="Hour of Day",
        xaxis=dict(range=[0,24], tickvals=list(range(0,25,2)),
                   ticktext=[f"{h}:00" for h in range(0,25,2)],
                   gridcolor=GRID_CLR, color=TEXT_CLR),
        barmode="overlay", showlegend=False)
    return fig

def radar_chart(metrics_unc, metrics_smart):
    cats = ["Peak Load","Voltage Stability","THD Control","Temp Safety","Utilisation"]
    def score(m):
        return [
            max(0, 100 - m["peak_loading_pct"]),
            max(0, (m["voltage_pu"].mean() - 0.85) / 0.20 * 100),
            max(0, 100 - m["thd"].mean() * 4),
            max(0, 100 - (m["transformer_temp"].max() - 35) / 60 * 100),
            min(100, m["peak_loading_pct"] * 0.8),
        ]
    unc_s = score(metrics_unc)
    smt_s = score(metrics_smart)
    fig = go.Figure()
    fig.add_trace(go.Scatterpolar(r=unc_s+[unc_s[0]], theta=cats+[cats[0]],
        name="Uncontrolled", fill="toself",
        line_color="#ff4d6d", fillcolor="rgba(255,77,109,0.15)"))
    fig.add_trace(go.Scatterpolar(r=smt_s+[smt_s[0]], theta=cats+[cats[0]],
        name="Smart Charging", fill="toself",
        line_color="#00c4ff", fillcolor="rgba(0,196,255,0.15)"))
    fig.update_layout(paper_bgcolor=PAPER_BG,
        polar=dict(bgcolor=BG,
            radialaxis=dict(range=[0,100], gridcolor=GRID_CLR, color=TEXT_CLR),
            angularaxis=dict(gridcolor=GRID_CLR, color="#e2e8f0")),
        font=FONT,
        legend=dict(bgcolor="rgba(0,0,0,0)", font=dict(color=TEXT_CLR)),
        title=dict(text="Grid Health Score", font=dict(color="#e2e8f0")),
        height=320, margin=dict(l=60, r=60, t=50, b=30))
    return fig