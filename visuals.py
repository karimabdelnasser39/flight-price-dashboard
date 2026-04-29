import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

from Preprocessing import duration_to_float   # single source of truth

COLORS   = px.colors.qualitative.Vivid
TEMPLATE = "plotly_white"


def _ensure_float_duration(df: pd.DataFrame) -> pd.DataFrame:
    """Return a copy of df with duration as float hours."""
    df = df.copy()
    if df["duration"].dtype == object:
        df["duration"] = df["duration"].apply(duration_to_float)
    return df


# ══════════════════════════════════════════════════════════════════════════════
# KPIs
# ══════════════════════════════════════════════════════════════════════════════

def get_kpis(df: pd.DataFrame) -> dict:
    df = _ensure_float_duration(df)
    return {
        "avg_price":      round(float(df["price"].mean()), 0),
        "economy_count":  int((df["class"] == "Economy").sum()),
        "business_count": int((df["class"] == "Business").sum()),
        "avg_duration":   round(float(df["duration"].mean()), 2),
        "num_airlines":   int(df["airline"].nunique()),
    }


# ══════════════════════════════════════════════════════════════════════════════
# CHARTS
# ══════════════════════════════════════════════════════════════════════════════

def chart_avg_price_by_airline(df: pd.DataFrame) -> go.Figure:
    avg = (
        df.groupby("airline")["price"]
        .mean().reset_index()
        .sort_values("price", ascending=False)
    )
    avg["price"] = avg["price"].round(0)
    fig = px.bar(
        avg, x="airline", y="price", color="airline", text="price",
        title="Average price by airline",
        labels={"price": "Avg price (INR)", "airline": "Airline"},
        color_discrete_sequence=COLORS, template=TEMPLATE,
    )
    fig.update_traces(texttemplate="%{text:,.0f}", textposition="outside")
    fig.update_layout(
        showlegend=False,
        margin=dict(t=40, b=20),
        yaxis=dict(range=[0, avg["price"].max() * 1.18]),
    )
    return fig


def chart_class_distribution(df: pd.DataFrame) -> go.Figure:
    counts = df["class"].value_counts().reset_index()
    counts.columns = ["class", "count"]
    fig = px.pie(
        counts, names="class", values="count",
        title="Economy vs Business tickets",
        color_discrete_sequence=["#6366f1", "#f59e0b"],
        template=TEMPLATE,
    )
    fig.update_traces(textinfo="percent+label", pull=[0.03, 0.03])
    fig.update_layout(margin=dict(t=40, b=20))
    return fig


def chart_price_by_source_destination(df: pd.DataFrame) -> go.Figure:
    pivot = (
        df.groupby(["source_city", "destination_city"])["price"]
        .mean().round(0).reset_index()
        .pivot(index="source_city", columns="destination_city", values="price")
        # Keep NaN as NaN — avoids misleading zero-price cells in the heatmap
    )
    fig = px.imshow(
        pivot,
        text_auto=".0f",
        color_continuous_scale="Blues",
        title="Avg price — source to destination (INR)",
        labels={"x": "Destination", "y": "Source", "color": "Avg price"},
        template=TEMPLATE,
        aspect="auto",
    )
    fig.update_layout(margin=dict(t=40, b=20))
    return fig


def chart_avg_duration_by_airline(df: pd.DataFrame) -> go.Figure:
    df = _ensure_float_duration(df)
    avg = (
        df.groupby("airline")["duration"]
        .mean().round(2).reset_index()
        .sort_values("duration")
    )
    fig = px.bar(
        avg, x="duration", y="airline", orientation="h",
        color="duration", text="duration",
        title="Average flight duration by airline (hours)",
        labels={"duration": "Avg duration (h)", "airline": "Airline"},
        color_continuous_scale="Teal", template=TEMPLATE,
    )
    fig.update_traces(texttemplate="%{text:.2f}h", textposition="outside")
    fig.update_layout(
        showlegend=False,
        margin=dict(t=40, b=20),
        xaxis=dict(range=[0, avg["duration"].max() * 1.35]),
    )
    return fig


def chart_price_by_stops(df: pd.DataFrame) -> go.Figure:
    fig = px.box(
        df, x="stops", y="price", color="stops",
        title="Price distribution by number of stops",
        labels={"price": "Price (INR)", "stops": "Stops"},
        color_discrete_sequence=COLORS, template=TEMPLATE, points="outliers",
    )
    fig.update_layout(showlegend=False, margin=dict(t=40, b=20))
    return fig


def chart_price_trend_days_left(df: pd.DataFrame) -> go.Figure:
    trend = (
        df.groupby(["days_left", "class"])["price"]
        .mean().round(0).reset_index()
    )
    fig = px.line(
        trend, x="days_left", y="price", color="class", markers=True,
        title="Average price vs days left before flight",
        labels={"days_left": "Days before flight", "price": "Avg price (INR)"},
        color_discrete_map={"Economy": "#6366f1", "Business": "#f59e0b"},
        template=TEMPLATE,
    )
    fig.update_layout(hovermode="x unified", margin=dict(t=40, b=20))
    return fig


def chart_feature_importance(
    feature_names: list[str],
    importances: "np.ndarray",
) -> go.Figure:
    imp = (
        pd.Series(importances, index=feature_names)
        .sort_values(ascending=True)
        .tail(12)
        .reset_index()
    )
    imp.columns = ["feature", "importance"]
    fig = px.bar(
        imp, x="importance", y="feature", orientation="h",
        color="importance", color_continuous_scale="Viridis",
        title="Feature importance (Random Forest)",
        labels={"feature": "", "importance": "Importance score"},
        template=TEMPLATE,
    )
    fig.update_layout(showlegend=False, margin=dict(t=40, b=20))
    return fig