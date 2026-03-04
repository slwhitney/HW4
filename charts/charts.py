# charts/charts.py
from __future__ import annotations

import altair as alt
import pandas as pd


def chart_q1_team_performance(standings: pd.DataFrame) -> alt.Chart:
    team_select = alt.selection_point(fields=["team"], name="team_sel")

    metric_param = alt.param(
        name="metric",
        value="points",
        bind=alt.binding_select(
            options=["points", "wins", "goal_diff", "position"],
            labels=["Points", "Wins", "Goal Difference", "League Position"],
            name="Q1 Metric: ",
        ),
    )

    lines = (
        alt.Chart(standings)
        .mark_line(strokeWidth=1.5)
        .encode(
            x=alt.X("season:N", title="Season", axis=alt.Axis(labelAngle=0)),
            y=alt.Y("y_val:Q", title=""),
            color=alt.condition(team_select, alt.Color("team:N", legend=None), alt.value("lightgray")),
            opacity=alt.condition(team_select, alt.value(1.0), alt.value(0.3)),
            detail="team:N",
        )
        .transform_calculate(y_val="datum[metric]")
    )

    dots = (
        alt.Chart(standings)
        .mark_circle(size=80)
        .encode(
            x=alt.X("season:N"),
            y=alt.Y("y_val:Q"),
            color=alt.condition(team_select, alt.Color("team:N", legend=None), alt.value("lightgray")),
            opacity=alt.condition(team_select, alt.value(1.0), alt.value(0.3)),
            tooltip=[
                alt.Tooltip("team:N", title="Team"),
                alt.Tooltip("season:N", title="Season"),
                alt.Tooltip("points:Q", title="Points"),
                alt.Tooltip("wins:Q", title="Wins"),
                alt.Tooltip("goal_diff:Q", title="Goal Diff"),
                alt.Tooltip("position:Q", title="Position"),
            ],
        )
        .transform_calculate(y_val="datum[metric]")
    )

    labels = (
        alt.Chart(standings[standings["season"] == "2024-25"])
        .mark_text(align="left", dx=6, fontSize=10)
        .encode(
            x=alt.X("season:N"),
            y=alt.Y("y_val:Q"),
            text=alt.condition(team_select, alt.Text("team:N"), alt.value("")),
            opacity=alt.condition(team_select, alt.value(1.0), alt.value(0.0)),
            color=alt.condition(team_select, alt.Color("team:N", legend=None), alt.value("lightgray")),
        )
        .transform_calculate(y_val="datum[metric]")
    )

    q1_chart = (
        (lines + dots + labels)
        .add_params(team_select, metric_param)
        .properties(
            width=350,
            height=450,
            title=alt.TitleParams(
                "Q1: Team Performance by Season",
                subtitle="Click a dot to highlight a team across views",
            ),
        )
    )

    return q1_chart


def chart_q2_attacking_performance(match_long):

    team_select = alt.selection_point(fields=['team'], name='team_sel')

    metric_q2 = alt.param(
        name='metric_q2', value='goals',
        bind=alt.binding_select(
            options=['goals', 'shots', 'shots_on_target', 'corners', 'fouls'],
            labels=['Goals', 'Shots', 'Shots on Target', 'Corners', 'Fouls'],
            name='Q2 Metric: '
        )
    )

    season_q2 = alt.param(
        name='season_q2', value='2024-25',
        bind=alt.binding_radio(options=['2023-24', '2024-25'], name='Q2 Season: ')
    )

    background_lines = (
        alt.Chart(match_long)
        .mark_line(strokeWidth=1)
        .encode(
            x=alt.X('matchweek:Q', title='Matchweek', scale=alt.Scale(domain=[1, 38])),
            y=alt.Y('y_val:Q', title='Metric Value'),
            detail='team:N',
            color=alt.value('lightgray'),
            opacity=alt.value(0.3)
        )
        .transform_filter('datum.season == season_q2')
        .transform_calculate(y_val='datum[metric_q2]')
    )

    home_line = (
        alt.Chart(match_long)
        .mark_line(strokeWidth=2.5)
        .encode(
            x=alt.X('matchweek:Q', scale=alt.Scale(domain=[1, 38])),
            y=alt.Y('y_val:Q'),
            color=alt.value('#1f77b4'),
            tooltip=[
                alt.Tooltip('team:N'),
                alt.Tooltip('matchweek:Q'),
                alt.Tooltip('opponent:N'),
                alt.Tooltip('y_val:Q', title='Value')
            ]
        )
        .transform_filter(team_select)
        .transform_filter('datum.season == season_q2')
        .transform_filter('datum.venue == "Home"')
        .transform_calculate(y_val='datum[metric_q2]')
    )

    away_line = (
        alt.Chart(match_long)
        .mark_line(strokeWidth=2.5, strokeDash=[4, 2])
        .encode(
            x=alt.X('matchweek:Q', scale=alt.Scale(domain=[1, 38])),
            y=alt.Y('y_val:Q'),
            color=alt.value('#ff7f0e'),
            tooltip=[
                alt.Tooltip('team:N'),
                alt.Tooltip('matchweek:Q'),
                alt.Tooltip('opponent:N'),
                alt.Tooltip('y_val:Q', title='Value')
            ]
        )
        .transform_filter(team_select)
        .transform_filter('datum.season == season_q2')
        .transform_filter('datum.venue == "Away"')
        .transform_calculate(y_val='datum[metric_q2]')
    )

    home_dots = (
        alt.Chart(match_long)
        .mark_circle(size=50)
        .encode(
            x=alt.X('matchweek:Q', scale=alt.Scale(domain=[1, 38])),
            y=alt.Y('y_val:Q'),
            color=alt.value('#1f77b4'),
            tooltip=[
                alt.Tooltip('team:N'),
                alt.Tooltip('matchweek:Q'),
                alt.Tooltip('opponent:N'),
                alt.Tooltip('y_val:Q', title='Value')
            ]
        )
        .transform_filter(team_select)
        .transform_filter('datum.season == season_q2')
        .transform_filter('datum.venue == "Home"')
        .transform_calculate(y_val='datum[metric_q2]')
    )

    away_dots = (
        alt.Chart(match_long)
        .mark_circle(size=50)
        .encode(
            x=alt.X('matchweek:Q', scale=alt.Scale(domain=[1, 38])),
            y=alt.Y('y_val:Q'),
            color=alt.value('#ff7f0e'),
            tooltip=[
                alt.Tooltip('team:N'),
                alt.Tooltip('matchweek:Q'),
                alt.Tooltip('opponent:N'),
                alt.Tooltip('y_val:Q', title='Value')
            ]
        )
        .transform_filter(team_select)
        .transform_filter('datum.season == season_q2')
        .transform_filter('datum.venue == "Away"')
        .transform_calculate(y_val='datum[metric_q2]')
    )

    q2_chart = (
        (background_lines + home_line + away_line + home_dots + away_dots)
        .add_params(team_select, metric_q2, season_q2)
        .properties(
            width=450,
            height=450,
            title=alt.TitleParams(
                'Q2: Attacking Performance Over the Season',
                subtitle='Blue solid = Home  |  Orange dashed = Away'
            )
        )
    )

    return q2_chart
