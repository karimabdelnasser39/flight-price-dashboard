import logging

from dash import dcc, html, Input, Output, State
import plotly.graph_objects as go

import visuals
import model as mdl

logger = logging.getLogger(__name__)

# ── colour tokens ──────────────────────────────────────────────────────────────
C = {
    "bg":      "#0f172a",
    "sidebar": "#1e293b",
    "card":    "#1e293b",
    "border":  "#334155",
    "accent":  "#6366f1",
    "accent2": "#f59e0b",
    "success": "#10b981",
    "text":    "#f1f5f9",
    "muted":   "#94a3b8",
    "white":   "#ffffff",
}

FONT = "Inter, Segoe UI, sans-serif"


# ══════════════════════════════════════════════════════════════════════════════
# SMALL HELPERS
# ══════════════════════════════════════════════════════════════════════════════

def _section_title(text):
    return html.Div(text, style={
        "color":         C["muted"],
        "fontSize":      "11px",
        "fontWeight":    "700",
        "letterSpacing": "0.1em",
        "textTransform": "uppercase",
        "marginBottom":  "8px",
        "marginTop":     "20px",
    })


def _label(text):
    return html.P(text, style={
        "color":        C["muted"],
        "fontSize":     "11px",
        "fontWeight":   "600",
        "marginBottom": "4px",
        "marginTop":    "12px",
    })


def _dropdown(id_, options, value=None, multi=False, placeholder="Select…"):
    return dcc.Dropdown(
        id=id_,
        options=[{"label": o, "value": o} for o in options],
        value=value,
        multi=multi,
        placeholder=placeholder,
        # style applies to the outer wrapper div
        style={
            "backgroundColor": C["border"],
            "color":           C["text"],
            "border":          "none",
            "borderRadius":    "8px",
            "fontSize":        "13px",
        },
        # These override the internal react-select sub-components directly
        optionHeight=36,
        className="dash-dropdown-dark",
    )


def _fmt_kpi(value) -> str:
    """Format a KPI value safely regardless of int/float type."""
    if isinstance(value, float) and not value.is_integer():
        return f"{value:,.2f}"
    return f"{int(value):,}"


def _kpi_card(title, value, unit="", color=None):
    color = color or C["accent"]
    return html.Div([
        html.P(title, style={
            "color":         C["muted"],
            "fontSize":      "12px",
            "fontWeight":    "600",
            "marginBottom":  "6px",
            "textTransform": "uppercase",
            "letterSpacing": "0.05em",
        }),
        html.P([
            html.Span(_fmt_kpi(value), style={
                "fontSize":  "28px",
                "fontWeight":"700",
                "color":     color,
            }),
            html.Span(f" {unit}", style={
                "fontSize": "13px",
                "color":    C["muted"],
            }),
        ], style={"margin": "0"}),
    ], style={
        "background":   C["card"],
        "borderRadius": "12px",
        "padding":      "20px 24px",
        "border":       f"1px solid {C['border']}",
        "borderLeft":   f"4px solid {color}",
        "flex":         "1",
        "minWidth":     "160px",
    })


def _graph_card(graph_id, title=""):
    return html.Div([
        html.P(title, style={
            "color":        C["text"],
            "fontSize":     "14px",
            "fontWeight":   "600",
            "marginBottom": "8px",
        }) if title else None,
        dcc.Graph(
            id=graph_id,
            config={"displayModeBar": False},
            style={"height": "320px"},
        ),
    ], style={
        "background":   C["card"],
        "borderRadius": "12px",
        "padding":      "20px",
        "border":       f"1px solid {C['border']}",
        "flex":         "1",
        "minWidth":     "0",
    })


def _divider():
    return html.Hr(style={
        "border":    "none",
        "borderTop": f"1px solid {C['border']}",
        "margin":    "32px 0",
    })


# ══════════════════════════════════════════════════════════════════════════════
# SIDEBAR
# ══════════════════════════════════════════════════════════════════════════════

def build_sidebar(opts):
    return html.Div([

        html.Div([
            html.Div("✈", style={"fontSize": "28px", "marginBottom": "4px"}),
            html.H1("Flight Price", style={
                "color": C["text"], "fontSize": "18px",
                "fontWeight": "700", "margin": "0",
            }),
            html.P("Analytics Dashboard", style={
                "color":         C["accent"],
                "fontSize":      "11px",
                "fontWeight":    "600",
                "letterSpacing": "0.08em",
                "margin":        "2px 0 0 0",
            }),
        ], style={
            "marginBottom": "28px",
            "paddingBottom": "20px",
            "borderBottom": f"1px solid {C['border']}",
        }),

        _section_title("Dashboard filters"),

        _label("Airline"),
        _dropdown("filter-airline", opts["airline"], multi=True,
                  placeholder="All airlines"),

        _label("Class"),
        _dropdown("filter-class", opts["class"], multi=True,
                  placeholder="All classes"),

        _label("Source city"),
        _dropdown("filter-source", opts["source_city"], multi=True,
                  placeholder="All cities"),

        _label("Destination city"),
        _dropdown("filter-dest", opts["destination_city"], multi=True,
                  placeholder="All cities"),

        _label("Stops"),
        _dropdown("filter-stops", opts["stops"], multi=True,
                  placeholder="All stops"),

        _label("Max price (INR)"),
        dcc.Slider(
            id="filter-price",
            min=1000, max=100000, step=1000, value=100000,
            marks={1000: "1K", 50000: "50K", 100000: "100K"},
            tooltip={"placement": "bottom", "always_visible": True},
        ),

        html.Div([
            html.P("Flight Price Dashboard", style={
                "color": C["muted"], "fontSize": "11px", "margin": "0",
            }),
            html.P("Built with Dash & Plotly", style={
                "color": C["border"], "fontSize": "10px", "margin": "4px 0 0 0",
            }),
        ], style={
            "marginTop": "auto",
            "paddingTop": "24px",
            "borderTop": f"1px solid {C['border']}",
        }),

    ], style={
        "width":         "260px",
        "flexShrink":    "0",
        "padding":       "28px 20px",
        "background":    C["sidebar"],
        "height":        "100vh",
        "overflowY":     "auto",
        "display":       "flex",
        "flexDirection": "column",
        "boxSizing":     "border-box",
        "borderRight":   f"1px solid {C['border']}",
    })


# ══════════════════════════════════════════════════════════════════════════════
# PART 1  —  EDA SECTION
# ══════════════════════════════════════════════════════════════════════════════

def build_part1(kpis):
    return html.Div([

        html.Div([
            html.Div([
                html.H2("Overview & Insights", style={
                    "color": C["text"], "fontSize": "22px",
                    "fontWeight": "700", "margin": "0",
                }),
                html.P(
                    "Explore flight pricing patterns across airlines, routes and travel classes.",
                    style={"color": C["muted"], "fontSize": "13px",
                           "margin": "4px 0 0 0"},
                ),
            ]),
            html.Div([
                html.Span("● Live", style={
                    "color": C["success"], "fontSize": "12px",
                    "fontWeight": "600",
                }),
                html.Span(" data loaded", style={
                    "color": C["muted"], "fontSize": "12px",
                }),
            ]),
        ], style={
            "display": "flex", "justifyContent": "space-between",
            "alignItems": "center", "marginBottom": "24px",
        }),

        # ── KPI row ───────────────────────────────────────────────────────────
        html.Div([
            _kpi_card("Avg price",        int(kpis["avg_price"]),   "INR",     C["accent"]),
            _kpi_card("Economy tickets",  kpis["economy_count"],    "tickets", C["accent2"]),
            _kpi_card("Business tickets", kpis["business_count"],   "tickets", C["success"]),
            _kpi_card("Avg duration",     kpis["avg_duration"],     "hrs",     "#ec4899"),
            _kpi_card("Airlines",         kpis["num_airlines"],     "",        "#14b8a6"),
        ], style={
            "display": "flex", "gap": "16px",
            "flexWrap": "wrap", "marginBottom": "24px",
        }),

        # ── Row 1 ─────────────────────────────────────────────────────────────
        html.Div([
            _graph_card("chart-airline", "Average price by airline"),
            _graph_card("chart-class",   "Economy vs Business share"),
        ], style={"display": "flex", "gap": "16px", "marginBottom": "16px"}),

        # ── Row 2 ─────────────────────────────────────────────────────────────
        html.Div([
            _graph_card("chart-route", "Average price by route (source → destination)"),
        ], style={"display": "flex", "marginBottom": "16px"}),

        # ── Row 3 ─────────────────────────────────────────────────────────────
        html.Div([
            _graph_card("chart-stops",    "Price by number of stops"),
            _graph_card("chart-duration", "Average duration by airline"),
        ], style={"display": "flex", "gap": "16px", "marginBottom": "16px"}),

        # ── Row 4 ─────────────────────────────────────────────────────────────
        html.Div([
            _graph_card("chart-trend", "Price trend vs days left before flight"),
        ], style={"display": "flex", "marginBottom": "16px"}),

    ])


# ══════════════════════════════════════════════════════════════════════════════
# PART 2  —  ML PREDICTION SECTION
# ══════════════════════════════════════════════════════════════════════════════

def build_part2(opts, metrics):
    # Safe default for destination: pick index 1 if available, else 0
    dest_options = opts["destination_city"]
    dest_default = dest_options[1] if len(dest_options) > 1 else dest_options[0]

    return html.Div([

        _divider(),

        html.Div([
            html.H2("Price Prediction", style={
                "color": C["text"], "fontSize": "22px",
                "fontWeight": "700", "margin": "0",
            }),
            html.P(
                "Enter flight details on the left and get an AI-predicted price instantly.",
                style={"color": C["muted"], "fontSize": "13px",
                       "margin": "4px 0 0 0"},
            ),
        ], style={"marginBottom": "24px"}),

        # ── Model metrics pills ───────────────────────────────────────────────
        html.Div([
            html.Span(f"R²  {metrics['r2']}", style={
                "background": "#1e3a5f", "color": "#60a5fa",
                "borderRadius": "20px", "padding": "4px 14px",
                "fontSize": "12px", "fontWeight": "600", "marginRight": "8px",
            }),
            html.Span(f"MAE  ₹{metrics['mae']:,.0f}", style={
                "background": "#1a3a2a", "color": "#34d399",
                "borderRadius": "20px", "padding": "4px 14px",
                "fontSize": "12px", "fontWeight": "600", "marginRight": "8px",
            }),
            html.Span(f"RMSE  ₹{metrics['rmse']:,.0f}", style={
                "background": "#3b2a1a", "color": "#fbbf24",
                "borderRadius": "20px", "padding": "4px 14px",
                "fontSize": "12px", "fontWeight": "600",
            }),
        ], style={"marginBottom": "24px"}),

        # ── Two column layout ─────────────────────────────────────────────────
        html.Div([

            # LEFT: input form
            html.Div([
                html.P("Flight details", style={
                    "color": C["text"], "fontSize": "15px",
                    "fontWeight": "600", "marginBottom": "16px",
                }),

                html.Div([
                    html.Div([
                        _label("Airline"),
                        _dropdown("pred-airline", opts["airline"],
                                  value=opts["airline"][0]),
                    ], style={"flex": "1"}),
                    html.Div([
                        _label("Class"),
                        _dropdown("pred-class", opts["class"],
                                  value=opts["class"][0]),
                    ], style={"flex": "1"}),
                ], style={"display": "flex", "gap": "12px"}),

                html.Div([
                    html.Div([
                        _label("Source city"),
                        _dropdown("pred-source", opts["source_city"],
                                  value=opts["source_city"][0]),
                    ], style={"flex": "1"}),
                    html.Div([
                        _label("Destination city"),
                        _dropdown("pred-dest", dest_options,
                                  value=dest_default),
                    ], style={"flex": "1"}),
                ], style={"display": "flex", "gap": "12px"}),

                html.Div([
                    html.Div([
                        _label("Departure time"),
                        _dropdown("pred-dep", opts["departure_time"],
                                  value=opts["departure_time"][0]),
                    ], style={"flex": "1"}),
                    html.Div([
                        _label("Arrival time"),
                        _dropdown("pred-arr", opts["arrival_time"],
                                  value=opts["arrival_time"][0]),
                    ], style={"flex": "1"}),
                ], style={"display": "flex", "gap": "12px"}),

                html.Div([
                    html.Div([
                        _label("Stops"),
                        _dropdown("pred-stops", opts["stops"],
                                  value=opts["stops"][0]),
                    ], style={"flex": "1"}),
                    html.Div([
                        _label("Days before flight"),
                        dcc.Input(
                            id="pred-days",
                            type="number",
                            value=15, min=1, max=49, step=1,
                            style={
                                "width":        "100%",
                                "padding":      "8px 12px",
                                "background":   C["border"],
                                "border":       "none",
                                "borderRadius": "8px",
                                "color":        C["text"],
                                "fontSize":     "13px",
                                "boxSizing":    "border-box",
                            },
                        ),
                    ], style={"flex": "1"}),
                ], style={"display": "flex", "gap": "12px"}),

                _label("Duration (hours)"),
                dcc.Slider(
                    id="pred-duration",
                    min=0.5, max=50, step=0.5, value=2.5,
                    marks={1: "1h", 10: "10h", 20: "20h",
                           30: "30h", 40: "40h", 50: "50h"},
                    tooltip={"placement": "bottom", "always_visible": True},
                ),

                html.Div(style={"height": "24px"}),

                html.Button(
                    "Predict price →",
                    id="btn-predict",
                    n_clicks=0,
                    style={
                        "background":    C["accent"],
                        "color":         C["white"],
                        "border":        "none",
                        "borderRadius":  "10px",
                        "padding":       "12px 32px",
                        "fontSize":      "14px",
                        "fontWeight":    "700",
                        "cursor":        "pointer",
                        "width":         "100%",
                        "letterSpacing": "0.03em",
                    },
                ),

            ], style={
                "background":   C["card"],
                "borderRadius": "14px",
                "padding":      "24px",
                "border":       f"1px solid {C['border']}",
                "flex":         "1",
                "minWidth":     "0",
            }),

            # RIGHT: result + feature importance
            html.Div([

                html.Div([
                    html.P("Predicted price", style={
                        "color":         C["muted"],
                        "fontSize":      "12px",
                        "fontWeight":    "600",
                        "textTransform": "uppercase",
                        "letterSpacing": "0.08em",
                        "margin":        "0 0 8px 0",
                    }),
                    html.Div(id="pred-result", children="—", style={
                        "color":      C["accent"],
                        "fontSize":   "42px",
                        "fontWeight": "800",
                        "lineHeight": "1",
                    }),
                    html.P("INR", style={
                        "color":  C["muted"],
                        "fontSize": "13px",
                        "margin": "6px 0 0 0",
                    }),
                    # Error message — hidden by default
                    html.P(id="pred-error", children="", style={
                        "color":     "#f87171",
                        "fontSize":  "12px",
                        "margin":    "8px 0 0 0",
                        "minHeight": "16px",
                    }),
                ], style={
                    "background":   C["card"],
                    "borderRadius": "14px",
                    "padding":      "28px",
                    "border":       f"1px solid {C['border']}",
                    "borderLeft":   f"4px solid {C['accent']}",
                    "marginBottom": "16px",
                    "textAlign":    "center",
                }),

                html.Div([
                    html.P("Feature importance", style={
                        "color":      C["text"],
                        "fontSize":   "14px",
                        "fontWeight": "600",
                        "margin":     "0 0 8px 0",
                    }),
                    dcc.Graph(
                        id="chart-importance",
                        config={"displayModeBar": False},
                        style={"height": "340px"},
                    ),
                ], style={
                    "background":   C["card"],
                    "borderRadius": "14px",
                    "padding":      "20px",
                    "border":       f"1px solid {C['border']}",
                }),

            ], style={
                "flex":          "1",
                "minWidth":      "0",
                "display":       "flex",
                "flexDirection": "column",
            }),

        ], style={"display": "flex", "gap": "20px", "alignItems": "flex-start"}),
    ])


# ══════════════════════════════════════════════════════════════════════════════
# FULL LAYOUT
# ══════════════════════════════════════════════════════════════════════════════

def build_layout(df, bundle):
    kpis    = visuals.get_kpis(df)
    opts    = mdl.get_options(df)
    metrics = bundle["metrics"]

    return html.Div([
        build_sidebar(opts),
        html.Div([
            build_part1(kpis),
            build_part2(opts, metrics),
            html.Div(style={"height": "40px"}),
        ], style={
            "flex":      "1",
            "padding":   "28px 32px",
            "overflowY": "auto",
            "height":    "100vh",
            "boxSizing": "border-box",
        }),
    ], style={
        "display":    "flex",
        "background": C["bg"],
        "fontFamily": FONT,
        "minHeight":  "100vh",
    })


# ══════════════════════════════════════════════════════════════════════════════
# CALLBACKS
# ══════════════════════════════════════════════════════════════════════════════

def register_callbacks(app, df, bundle):

    def _filter(airlines, classes, sources, dests, stops_sel, max_price):
        d = df.copy()
        if airlines:  d = d[d["airline"].isin(airlines)]
        if classes:   d = d[d["class"].isin(classes)]
        if sources:   d = d[d["source_city"].isin(sources)]
        if dests:     d = d[d["destination_city"].isin(dests)]
        if stops_sel: d = d[d["stops"].isin(stops_sel)]
        d = d[d["price"] <= max_price]
        return d if len(d) > 0 else df   # fallback to full df if result is empty

    # ── EDA callback ──────────────────────────────────────────────────────────
    @app.callback(
        Output("chart-airline",  "figure"),
        Output("chart-class",    "figure"),
        Output("chart-route",    "figure"),
        Output("chart-stops",    "figure"),
        Output("chart-duration", "figure"),
        Output("chart-trend",    "figure"),
        Input("filter-airline",  "value"),
        Input("filter-class",    "value"),
        Input("filter-source",   "value"),
        Input("filter-dest",     "value"),
        Input("filter-stops",    "value"),
        Input("filter-price",    "value"),
    )
    def update_eda(airlines, classes, sources, dests, stops_sel, max_price):
        d = _filter(airlines, classes, sources, dests, stops_sel, max_price)
        return (
            visuals.chart_avg_price_by_airline(d),
            visuals.chart_class_distribution(d),
            visuals.chart_price_by_source_destination(d),
            visuals.chart_price_by_stops(d),
            visuals.chart_avg_duration_by_airline(d),
            visuals.chart_price_trend_days_left(d),
        )

    # ── Prediction callback ───────────────────────────────────────────────────
    # feature importance is cheap and static — pre-compute it once
    _imp_fig = visuals.chart_feature_importance(
        bundle["feature_names"],
        bundle["model"].feature_importances_,
    )

    @app.callback(
        Output("pred-result",      "children"),
        Output("pred-error",       "children"),
        Output("chart-importance", "figure"),
        Input("btn-predict",       "n_clicks"),
        State("pred-airline",  "value"),
        State("pred-class",    "value"),
        State("pred-source",   "value"),
        State("pred-dest",     "value"),
        State("pred-dep",      "value"),
        State("pred-arr",      "value"),
        State("pred-stops",    "value"),
        State("pred-days",     "value"),
        State("pred-duration", "value"),
        prevent_initial_call=True,   # only fire on actual button click
    )
    def predict_price(n_clicks, airline, cls, source, dest,
                      dep, arr, stops, days, duration):

        inputs = {
            "airline":          airline,
            "source_city":      source,
            "destination_city": dest,
            "departure_time":   dep,
            "arrival_time":     arr,
            "stops":            stops,
            "class":            cls,
            "duration":         duration,
            "days_left":        days,
        }

        # Validate all fields are filled
        missing = [k for k, v in inputs.items() if v is None]
        if missing:
            return "—", f"Please fill in: {', '.join(missing)}", _imp_fig

        try:
            price = mdl.predict(bundle, inputs)
            return f"{price:,.0f}", "", _imp_fig
        except Exception as exc:
            logger.exception("Prediction failed: %s", exc)
            return "—", f"Prediction error: {exc}", _imp_fig