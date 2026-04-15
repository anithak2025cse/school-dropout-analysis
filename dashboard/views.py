"""
Django views for the School Dropout Analysis Dashboard.
"""
import json
from django.shortcuts import render
from django.http import JsonResponse

from dashboard.utils import analysis as ana
from dashboard.utils import charts as ch
from dashboard.utils.db import get_states, get_years, get_education_levels


# ─── Shared context helpers ─────────────────────────────────────────────────
def _base_ctx():
    return {
        "states": get_states(),
        "years": get_years(),
        "levels": get_education_levels(),
    }


# ─── Home ────────────────────────────────────────────────────────────────────
def home(request):
    return render(request, "dashboard/index.html", _base_ctx())


# ─── Main Dashboard ──────────────────────────────────────────────────────────
def dashboard(request):
    kpi = ana.get_kpi_summary()
    level_data = ana.dropout_by_level()
    state_data = ana.dropout_by_state()
    gender_trend = ana.gender_trend_by_year()
    year_trend = ana.trend_by_year()

    ctx = {
        **_base_ctx(),
        "kpi": kpi,
        "chart_level": ch.chart_dropout_by_level(level_data),
        "chart_states": ch.chart_top_states(state_data),
        "chart_gender_trend": ch.chart_gender_trend(gender_trend),
        "chart_year_trend": ch.chart_year_trend(year_trend),
    }
    return render(request, "dashboard/dashboard.html", ctx)


# ─── Region Analysis ─────────────────────────────────────────────────────────
def region_analysis(request):
    selected_state = request.GET.get("state", "")
    selected_year = request.GET.get("year", "")

    state_data = ana.dropout_by_state(year=selected_year or None)
    district_data = ana.dropout_by_district(
        state=selected_state or None,
        year=selected_year or None
    )
    high_risk = ana.high_risk_regions(10)

    if selected_state:
        chart_data = ch.chart_top_districts(district_data, top_n=15)
        chart_title = f"District-wise Average Dropout Rate ({selected_state})"
    else:
        chart_data = ch.chart_top_states(state_data, top_n=15)
        chart_title = "State-wise Average Dropout Rate"

    ctx = {
        **_base_ctx(),
        "selected_state": selected_state,
        "selected_year": selected_year,
        "chart_states": chart_data,
        "chart_title": chart_title,
        "district_data": district_data,
        "high_risk": high_risk,
    }
    return render(request, "dashboard/region_analysis.html", ctx)


# ─── Gender Analysis ─────────────────────────────────────────────────────────
def gender_analysis(request):
    gender_state = ana.gender_gap_by_state()
    gender_trend = ana.gender_trend_by_year()
    urban_rural = ana.gender_by_urban_rural()

    ctx = {
        **_base_ctx(),
        "chart_gender_bar": ch.chart_gender_gap_bar(gender_state),
        "chart_gender_trend": ch.chart_gender_trend(gender_trend),
        "chart_urban_rural": ch.chart_gender_urban_rural(urban_rural),
        "gender_state_table": gender_state[:10],
    }
    return render(request, "dashboard/gender_analysis.html", ctx)


# ─── Infrastructure Analysis ─────────────────────────────────────────────────
def infrastructure(request):
    scatter_data = ana.infrastructure_scatter_data(600)
    corr = ana.correlation_matrix()
    infra_by_state = ana.infra_avg_by_state()

    ctx = {
        **_base_ctx(),
        "chart_scatter_toilet": ch.chart_infra_scatter(scatter_data, "toilet_availability_pct", "Toilet Availability (%)"),
        "chart_scatter_elec": ch.chart_infra_scatter(scatter_data, "electricity_pct", "Electricity (%)"),
        "chart_scatter_water": ch.chart_infra_scatter(scatter_data, "drinking_water_pct", "Drinking Water (%)"),
        "chart_infra_bar": ch.chart_infra_bar(infra_by_state),
        "chart_corr_heatmap": ch.chart_correlation_heatmap(corr),
    }
    return render(request, "dashboard/infrastructure.html", ctx)


# ─── Trends ──────────────────────────────────────────────────────────────────
def trends(request):
    selected_state = request.GET.get("state", "")
    selected_level = request.GET.get("level", "")

    year_trend = ana.trend_by_year(
        state=selected_state or None,
        level=selected_level or None
    )
    level_trend = ana.trend_by_level_and_year()
    ur_trend = ana.urban_rural_trend()

    ctx = {
        **_base_ctx(),
        "selected_state": selected_state,
        "selected_level": selected_level,
        "chart_year_trend": ch.chart_year_trend(year_trend),
        "chart_level_trend": ch.chart_level_trend(level_trend),
        "chart_urban_rural_trend": ch.chart_urban_rural_trend(ur_trend),
        "trend_table": year_trend,
    }
    return render(request, "dashboard/trends.html", ctx)


# ─── Reports ─────────────────────────────────────────────────────────────────
def reports(request):
    insights = ana.generate_text_insights()
    kpi = ana.get_kpi_summary()
    high_risk = ana.high_risk_regions(10)
    gap_data = ana.gender_gap_by_state()[:5]
    level_data = ana.dropout_by_level()
    trend_data = ana.trend_by_year()

    recommendations = [
        "Prioritize infrastructure investment in districts with toilet availability below 60% — these show 2× higher dropout rates.",
        "Implement targeted scholarship programs for girl students in Bihar, Rajasthan, and Uttar Pradesh where gender gaps exceed 5%.",
        "Increase teacher recruitment in high-poverty rural districts where teacher–student ratios exceed 1:45.",
        "Launch community awareness campaigns in rural areas — rural dropout rates are 25–35% higher than urban.",
        "Track secondary-level dropout rates closely — they are 3–4× higher than primary level and require urgent intervention.",
        "Expand midday meal programs and conditional cash transfer schemes to address poverty-linked dropout in Chhattisgarh and Jharkhand."
    ]

    ctx = {
        **_base_ctx(),
        "insights": insights,
        "kpi": kpi,
        "high_risk": high_risk,
        "gender_gap_top5": gap_data,
        "level_data": level_data,
        "trend_data": trend_data,
        "chart_year_trend": ch.chart_year_trend(trend_data),
        "chart_level": ch.chart_dropout_by_level(level_data),
        "recommendations": recommendations,
    }
    return render(request, "dashboard/reports.html", ctx)


# ─── JSON API endpoint ───────────────────────────────────────────────────────
def api_data(request):
    dtype = request.GET.get("type", "trend")
    state = request.GET.get("state")
    year = request.GET.get("year")
    level = request.GET.get("level")

    if dtype == "trend":
        data = ana.trend_by_year(state=state, level=level)
    elif dtype == "state":
        data = ana.dropout_by_state(year=year)
    elif dtype == "gender":
        data = ana.gender_trend_by_year()
    elif dtype == "level":
        data = ana.dropout_by_level(year=year, state=state)
    else:
        data = []

    return JsonResponse({"data": data})
