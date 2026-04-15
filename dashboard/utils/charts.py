"""
Plotly chart generators — return JSON strings for embedding in templates.
"""
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import numpy as np


PALETTE = {
    "primary": "#00d4ff",
    "secondary": "#7b2ff7",
    "boys": "#3b82f6",
    "girls": "#ec4899",
    "danger": "#f43f5e",
    "success": "#10b981",
    "warning": "#f59e0b",
    "bg": "rgba(0,0,0,0)",
    "paper": "rgba(15,23,42,0.0)",
    "font": "#e2e8f0",
    "grid": "rgba(148,163,184,0.15)",
}

LAYOUT_BASE = dict(
    paper_bgcolor=PALETTE["paper"],
    plot_bgcolor=PALETTE["bg"],
    font=dict(color=PALETTE["font"], family="Inter, sans-serif", size=12),
    margin=dict(l=40, r=20, t=50, b=40),
    legend=dict(bgcolor="rgba(15,23,42,0.6)", bordercolor="rgba(255,255,255,0.1)", borderwidth=1),
)

AXIS_STYLE = dict(
    gridcolor=PALETTE["grid"],
    linecolor="rgba(148,163,184,0.2)",
    zerolinecolor="rgba(148,163,184,0.2)",
    tickfont=dict(color=PALETTE["font"]),
    title_font=dict(color=PALETTE["font"]),
)


def _to_json(fig):
    return fig.to_json()


def chart_dropout_by_level(data):
    """Horizontal bar: dropout by education level."""
    if not data:
        return "{}"
    levels = [d["level"] for d in data]
    boys = [d["avg_boys"] for d in data]
    girls = [d["avg_girls"] for d in data]

    fig = go.Figure()
    fig.add_trace(go.Bar(name="Boys", y=levels, x=boys, orientation="h",
                         marker_color=PALETTE["boys"], opacity=0.9))
    fig.add_trace(go.Bar(name="Girls", y=levels, x=girls, orientation="h",
                         marker_color=PALETTE["girls"], opacity=0.9))
    fig.update_layout(**LAYOUT_BASE, title="Dropout Rate by Education Level",
                      barmode="group", xaxis=dict(title="Dropout Rate (%)", **AXIS_STYLE),
                      yaxis=dict(**AXIS_STYLE))
    return _to_json(fig)


def chart_top_states(data, top_n=10):
    """Bar chart: top states by dropout rate."""
    data = data[:top_n]
    states = [d["state"] for d in data]
    values = [d["avg_dropout"] for d in data]
    colors = [f"rgba({int(255*(v/max(values)))},50,150,0.85)" for v in values]

    fig = go.Figure(go.Bar(
        x=states, y=values,
        marker=dict(color=values, colorscale="RdYlGn_r", showscale=True,
                    colorbar=dict(title="Rate %", tickfont=dict(color=PALETTE["font"]))),
        text=[f"{v}%" for v in values], textposition="outside",
        textfont=dict(color=PALETTE["font"]),
    ))
    fig.update_layout(**LAYOUT_BASE, title="Top States by Average Dropout Rate",
                      xaxis=dict(tickangle=-35, **AXIS_STYLE),
                      yaxis=dict(title="Dropout Rate (%)", **AXIS_STYLE))
    return _to_json(fig)


def chart_top_districts(data, top_n=10):
    """Bar chart: top districts by dropout rate."""
    data = data[:top_n]
    if not data:
        return "{}"
    districts = [d["district"] for d in data]
    values = [d["avg_dropout"] for d in data]

    fig = go.Figure(go.Bar(
        x=districts, y=values,
        marker=dict(color=values, colorscale="RdYlGn_r", showscale=True,
                    colorbar=dict(title="Rate %", tickfont=dict(color=PALETTE["font"]))),
        text=[f"{v}%" for v in values], textposition="outside",
        textfont=dict(color=PALETTE["font"]),
    ))
    fig.update_layout(**LAYOUT_BASE, title="Top Districts by Average Dropout Rate",
                      xaxis=dict(tickangle=-35, **AXIS_STYLE),
                      yaxis=dict(title="Dropout Rate (%)", **AXIS_STYLE))
    return _to_json(fig)


def chart_gender_gap_bar(data, top_n=15):
    """Side-by-side bar for gender gap by state."""
    data = data[:top_n]
    states = [d["state"] for d in data]
    boys = [d["avg_boys"] for d in data]
    girls = [d["avg_girls"] for d in data]
    gaps = [d["gap"] for d in data]

    fig = go.Figure()
    fig.add_trace(go.Bar(name="Boys", x=states, y=boys, marker_color=PALETTE["boys"], opacity=0.85))
    fig.add_trace(go.Bar(name="Girls", x=states, y=girls, marker_color=PALETTE["girls"], opacity=0.85))
    fig.update_layout(**LAYOUT_BASE, title="Gender-wise Dropout Rate by State",
                      barmode="group",
                      xaxis=dict(tickangle=-40, **AXIS_STYLE),
                      yaxis=dict(title="Dropout Rate (%)", **AXIS_STYLE))
    return _to_json(fig)


def chart_gender_trend(data):
    """Line chart: boys vs girls dropout over years."""
    years = [d["year"] for d in data]
    boys = [d["avg_boys"] for d in data]
    girls = [d["avg_girls"] for d in data]
    gaps = [d["gap"] for d in data]

    fig = make_subplots(specs=[[{"secondary_y": True}]])
    fig.add_trace(go.Scatter(x=years, y=boys, name="Boys", mode="lines+markers",
                             line=dict(color=PALETTE["boys"], width=3),
                             marker=dict(size=7)), secondary_y=False)
    fig.add_trace(go.Scatter(x=years, y=girls, name="Girls", mode="lines+markers",
                             line=dict(color=PALETTE["girls"], width=3),
                             marker=dict(size=7)), secondary_y=False)
    fig.add_trace(go.Scatter(x=years, y=gaps, name="Gender Gap", mode="lines",
                             line=dict(color=PALETTE["warning"], width=2, dash="dot"),
                             fill="tozeroy", fillcolor="rgba(245,158,11,0.1)"), secondary_y=True)
    fig.update_layout(**LAYOUT_BASE, title="Gender Dropout Trend (2015–2023)")
    fig.update_yaxes(title_text="Dropout Rate (%)", **AXIS_STYLE, secondary_y=False)
    fig.update_yaxes(title_text="Gender Gap (%)", **AXIS_STYLE, secondary_y=True)
    fig.update_xaxes(**AXIS_STYLE)
    return _to_json(fig)


def chart_year_trend(data):
    """Main trend line chart."""
    years = [d["year"] for d in data]
    values = [d["avg_dropout"] for d in data]

    fig = go.Figure()
    fig.add_trace(go.Scatter(
        x=years, y=values, mode="lines+markers",
        line=dict(color=PALETTE["primary"], width=3),
        marker=dict(size=8, color=PALETTE["primary"],
                    line=dict(color="white", width=2)),
        fill="tozeroy", fillcolor="rgba(0,212,255,0.08)",
        name="National Average",
    ))
    fig.update_layout(**LAYOUT_BASE, title="Year-wise National Dropout Trend",
                      xaxis=dict(title="Year", dtick=1, **AXIS_STYLE),
                      yaxis=dict(title="Dropout Rate (%)", **AXIS_STYLE))
    return _to_json(fig)


def chart_level_trend(data):
    """Multi-line: dropout trend per education level."""
    colors = [PALETTE["primary"], PALETTE["secondary"], PALETTE["warning"], PALETTE["danger"]]
    fig = go.Figure()
    for i, (level, records) in enumerate(data.items()):
        years = [r["year"] for r in records]
        vals = [r["avg_dropout"] for r in records]
        fig.add_trace(go.Scatter(x=years, y=vals, name=level, mode="lines+markers",
                                 line=dict(color=colors[i % len(colors)], width=2.5),
                                 marker=dict(size=6)))
    fig.update_layout(**LAYOUT_BASE, title="Dropout by Education Level Over Years",
                      xaxis=dict(title="Year", dtick=1, **AXIS_STYLE),
                      yaxis=dict(title="Dropout Rate (%)", **AXIS_STYLE))
    return _to_json(fig)


def chart_urban_rural_trend(data):
    """Urban vs Rural dropout trend."""
    fig = go.Figure()
    color_map = {"Rural": PALETTE["warning"], "Urban": PALETTE["primary"]}
    for area_type, records in data.items():
        years = [r["year"] for r in records]
        vals = [r["avg_dropout"] for r in records]
        fig.add_trace(go.Scatter(x=years, y=vals, name=area_type, mode="lines+markers",
                                 line=dict(color=color_map.get(area_type, "#fff"), width=3),
                                 marker=dict(size=8)))
    fig.update_layout(**LAYOUT_BASE, title="Urban vs Rural Dropout Trend",
                      xaxis=dict(title="Year", dtick=1, **AXIS_STYLE),
                      yaxis=dict(title="Dropout Rate (%)", **AXIS_STYLE))
    return _to_json(fig)


def chart_infra_scatter(data, x_field, x_label):
    """Scatter plot: infrastructure vs dropout."""
    x = [d[x_field] for d in data]
    y = [d["dropout_rate_total"] for d in data]
    states = [d["state"] for d in data]
    poverty = [d["poverty_index"] for d in data]

    fig = go.Figure(go.Scatter(
        x=x, y=y, mode="markers",
        marker=dict(
            size=7, opacity=0.7,
            color=poverty, colorscale="RdYlGn_r", showscale=True,
            colorbar=dict(title="Poverty Index", tickfont=dict(color=PALETTE["font"])),
            line=dict(color="rgba(255,255,255,0.2)", width=0.5),
        ),
        text=states,
        hovertemplate=f"<b>%{{text}}</b><br>{x_label}: %{{x:.1f}}%<br>Dropout: %{{y:.1f}}%<extra></extra>",
    ))

    # trendline
    if len(x) > 2:
        z = np.polyfit(x, y, 1)
        p = np.poly1d(z)
        x_line = np.linspace(min(x), max(x), 100)
        fig.add_trace(go.Scatter(x=x_line, y=p(x_line),
                                 mode="lines", name="Trend",
                                 line=dict(color=PALETTE["danger"], dash="dash", width=2)))

    fig.update_layout(**LAYOUT_BASE, title=f"{x_label} vs Dropout Rate",
                      xaxis=dict(title=x_label, **AXIS_STYLE),
                      yaxis=dict(title="Dropout Rate (%)", **AXIS_STYLE))
    return _to_json(fig)


def chart_infra_bar(data):
    """Bar chart: infrastructure averages vs dropout by state (top 15)."""
    data = sorted(data, key=lambda x: x["avg_dropout"], reverse=True)[:15]
    states = [d["state"] for d in data]

    fig = make_subplots(specs=[[{"secondary_y": True}]])
    fig.add_trace(go.Bar(x=states, y=[d["avg_toilet"] for d in data],
                         name="Toilet %", marker_color="rgba(0,212,255,0.7)", opacity=0.8), secondary_y=False)
    fig.add_trace(go.Bar(x=states, y=[d["avg_electricity"] for d in data],
                         name="Electricity %", marker_color="rgba(123,47,247,0.7)", opacity=0.8), secondary_y=False)
    fig.add_trace(go.Scatter(x=states, y=[d["avg_dropout"] for d in data],
                             name="Dropout Rate", mode="lines+markers",
                             line=dict(color=PALETTE["danger"], width=3),
                             marker=dict(size=8, color=PALETTE["danger"])), secondary_y=True)
    fig.update_layout(**LAYOUT_BASE, title="Infrastructure vs Dropout Rate by State",
                      barmode="group",
                      xaxis=dict(tickangle=-40, **AXIS_STYLE))
    fig.update_yaxes(title_text="Infrastructure (%)", **AXIS_STYLE, secondary_y=False)
    fig.update_yaxes(title_text="Dropout Rate (%)", **AXIS_STYLE, secondary_y=True)
    return _to_json(fig)


def chart_correlation_heatmap(corr_dict):
    """Correlation matrix heatmap."""
    labels = list(corr_dict.keys())
    z = [[corr_dict[row].get(col, 0) for col in labels] for row in labels]
    readable = {
        "dropout_rate_total": "Dropout Total",
        "dropout_rate_boys": "Dropout Boys",
        "dropout_rate_girls": "Dropout Girls",
        "poverty_index": "Poverty Index",
        "literacy_rate": "Literacy Rate",
        "toilet_availability_pct": "Toilet %",
        "electricity_pct": "Electricity %",
        "drinking_water_pct": "Water %",
        "teacher_student_ratio": "Teacher Ratio",
        "per_capita_income": "Per Capita Income",
    }
    labels_r = [readable.get(l, l) for l in labels]

    fig = go.Figure(go.Heatmap(
        z=z, x=labels_r, y=labels_r,
        colorscale="RdBu", zmid=0, zmin=-1, zmax=1,
        text=[[f"{v:.2f}" for v in row] for row in z],
        texttemplate="%{text}", textfont=dict(size=9, color="white"),
        colorbar=dict(tickfont=dict(color=PALETTE["font"])),
    ))
    fig.update_layout(
        **{**LAYOUT_BASE, "margin": dict(l=120, r=20, t=60, b=120)},
        title="Correlation Matrix — Dropout & Influencing Factors",
        xaxis=dict(tickangle=-40, tickfont=dict(size=10, color=PALETTE["font"])),
        yaxis=dict(tickfont=dict(size=10, color=PALETTE["font"]))
    )
    return _to_json(fig)


def chart_gender_urban_rural(data):
    """Grouped bar: gender comparison by urban/rural."""
    categories = list(data.keys())
    boys = [data[c]["avg_boys"] for c in categories]
    girls = [data[c]["avg_girls"] for c in categories]

    fig = go.Figure()
    fig.add_trace(go.Bar(name="Boys", x=categories, y=boys,
                         marker_color=PALETTE["boys"], opacity=0.85,
                         text=[f"{v}%" for v in boys], textposition="outside",
                         textfont=dict(color=PALETTE["font"])))
    fig.add_trace(go.Bar(name="Girls", x=categories, y=girls,
                         marker_color=PALETTE["girls"], opacity=0.85,
                         text=[f"{v}%" for v in girls], textposition="outside",
                         textfont=dict(color=PALETTE["font"])))
    fig.update_layout(**LAYOUT_BASE, title="Gender Dropout by Urban / Rural",
                      barmode="group",
                      xaxis=dict(**AXIS_STYLE),
                      yaxis=dict(title="Dropout Rate (%)", **AXIS_STYLE))
    return _to_json(fig)
