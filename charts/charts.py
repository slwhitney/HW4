import altair as alt
import pandas as pd

def base_theme():
    return {
        "config": {
            "view": {"stroke": None},
            "axis": {"labelFontSize": 12, "titleFontSize": 14},
            "legend": {"labelFontSize": 12, "titleFontSize": 14},
        }
    }

def chart_hook_temp_over_time(df: pd.DataFrame) -> alt.Chart:
    return (
        alt.Chart(df)
        .mark_line()
        .encode(
            x=alt.X("date:T", title="Date"),
            y=alt.Y("temp_max:Q", title="Daily max temp (°C)"),
            tooltip=[alt.Tooltip("date:T"), alt.Tooltip("temp_max:Q", format=".1f")],
        )
        .properties(height=320)
    )

def chart_context_seasonality(df: pd.DataFrame) -> alt.Chart:
    month_order = ["Jan","Feb","Mar","Apr","May","Jun","Jul","Aug","Sep","Oct","Nov","Dec"]
    return (
        alt.Chart(df)
        .mark_boxplot()
        .encode(
            x=alt.X("month_name:N", title="Month", sort=month_order),
            y=alt.Y("temp_max:Q", title="Daily max temp (°C)"),
        )
        .properties(height=320)
    )

def static_monthly_avg_max_temp(df: pd.DataFrame) -> alt.Chart:
    """
    Static chart: Average monthly max temperature (bar).
    Expects df with columns: date (datetime), temp_max (numeric).
    """
    d = df.copy()

    d["date"] = pd.to_datetime(d["date"])

    monthly = (
        d.assign(month=d["date"].dt.to_period("M").dt.to_timestamp())
         .groupby("month", as_index=False)
         .agg(avg_temp_max=("temp_max", "mean"))
    )

    chart = (
        alt.Chart(monthly)
        .mark_bar()
        .encode(
            x=alt.X("month:T", title="Month"),
            y=alt.Y("avg_temp_max:Q", title="Avg max temperature (°C)"),
            tooltip=[
                alt.Tooltip("month:T", title="Month"),
                alt.Tooltip("avg_temp_max:Q", title="Avg max temp (°C)", format=".1f"),
            ],
        )
        .properties(title="Average monthly max temperature in Seattle")
    )
    return chart


def interactive_brush_precip_filters_scatter(df: pd.DataFrame) -> alt.Chart:
    """
    Interactive chart: Brush a time window on precipitation; filters a scatterplot.
    Expects df with columns: date (datetime), precipitation, temp_max, temp_min, weather (optional).
    """
    d = df.copy()
    d["date"] = pd.to_datetime(d["date"])

    brush = alt.selection_interval(encodings=["x"], name="date_brush")

    precip_ts = (
        alt.Chart(d)
        .mark_area()
        .encode(
            x=alt.X("date:T", title="Date"),
            y=alt.Y("precipitation:Q", title="Precipitation (in)"),
            tooltip=[
                alt.Tooltip("date:T", title="Date"),
                alt.Tooltip("precipitation:Q", title="Precip (in)", format=".2f"),
            ],
        )
        .add_params(brush)
        .properties(height=140, title="Brush a date range to filter the scatterplot")
    )

    scatter = (
        alt.Chart(d)
        .mark_circle(size=60, opacity=0.5)
        .encode(
            x=alt.X("temp_max:Q", title="Max temperature (°C)"),
            y=alt.Y("precipitation:Q", title="Precipitation (in)"),
            tooltip=[
                alt.Tooltip("date:T", title="Date"),
                alt.Tooltip("temp_max:Q", title="Max temp (°C)", format=".1f"),
                alt.Tooltip("temp_min:Q", title="Min temp (°C)", format=".1f"),
                alt.Tooltip("precipitation:Q", title="Precip (in)", format=".2f"),
            ],
        )
        .transform_filter(brush)
        .properties(height=260, title="Temperature vs precipitation (filtered)")
        .interactive()  # lets you pan/zoom the scatter too
    )

    return alt.vconcat(precip_ts, scatter)

def chart_surprise_extremes(df: pd.DataFrame) -> alt.Chart:
    q = float(df["temp_max"].quantile(0.99))
    df2 = df.copy()
    df2["extreme"] = df2["temp_max"] >= q

    base = (
        alt.Chart(df2)
        .mark_point(filled=True, size=35)
        .encode(
            x=alt.X("date:T", title="Date"),
            y=alt.Y("temp_max:Q", title="Daily max temp (°C)"),
            color=alt.condition("datum.extreme", alt.value("red"), alt.value("lightgray")),
            tooltip=[alt.Tooltip("date:T"), alt.Tooltip("temp_max:Q", format=".1f")],
        )
        .properties(height=320)
    )

    rule = alt.Chart(pd.DataFrame({"q": [q]})).mark_rule(strokeDash=[6, 4]).encode(y="q:Q")
    return base + rule

def chart_explain_precip_vs_temp(df: pd.DataFrame) -> alt.Chart:
    return (
        alt.Chart(df)
        .mark_point(opacity=0.45)
        .encode(
            x=alt.X("precipitation:Q", title="Precipitation (in)"),
            y=alt.Y("temp_max:Q", title="Daily max temp (°C)"),
            tooltip=[
                "date:T",
                alt.Tooltip("precipitation:Q", format=".2f"),
                alt.Tooltip("temp_max:Q", format=".1f"),
            ],
        )
        .properties(height=320)
    )

def chart_dashboard(df: pd.DataFrame) -> alt.Chart:
    weather_types = sorted(df["weather"].unique())

    w_select = alt.selection_point(
        fields=["weather"],
        bind=alt.binding_select(options=weather_types, name="Weather: "),
    )
    brush = alt.selection_interval(encodings=["x"], name="Time window")

    line = (
        alt.Chart(df)
        .mark_line()
        .encode(
            x=alt.X("date:T", title="Date"),
            y=alt.Y("temp_max:Q", title="Daily max temp (°C)"),
            color=alt.Color("weather:N", title="Weather"),
            tooltip=["date:T", "weather:N", alt.Tooltip("temp_max:Q", format=".1f")],
        )
        .add_params(w_select, brush)
        .transform_filter(w_select)
        .properties(height=260)
    )

    hist = (
        alt.Chart(df)
        .mark_bar()
        .encode(
            x=alt.X("temp_max:Q", bin=alt.Bin(maxbins=30), title="Daily max temp (°C)"),
            y=alt.Y("count():Q", title="Days"),
            tooltip=[alt.Tooltip("count():Q", title="Days")],
        )
        .transform_filter(w_select)
        .transform_filter(brush)
        .properties(height=260)
    )

    return alt.vconcat(line, hist).resolve_scale(color="independent")
