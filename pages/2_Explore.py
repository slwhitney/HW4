# pages/2_Explore.py
import streamlit as st

from utils.io import load_prepped_data
from charts.charts import chart_q1_team_performance, chart_q2_attacking_performance

st.title("Explore")

data = load_prepped_data()

st.subheader("Q1: Team performance by season")
st.altair_chart(chart_q1_team_performance(data["standings"]), use_container_width=True)

with st.expander("Debug: show data shapes"):
    st.write("Standings shape:", data["standings"].shape)
    st.write("Match long shape:", data["match_long"].shape)
    st.write("Referee agg shape:", data["ref_agg"].shape)
st.markdown(
"""
### Understanding Chart 1: Team Performance by Season

The first visualization compares how each team performed across the two seasons in the dataset.
Each line represents a team, and the metric displayed can be changed using the dropdown menu
(e.g., points, wins, goal difference, or league position).

Clicking on a team's point highlights that team across the chart while fading the others,
making it easier to track how their performance changes between seasons. This view provides
a quick overview of which teams consistently perform well and which teams experience large
season-to-season swings.

To explore how performance develops throughout a season, the next chart shows match-by-match
attacking statistics.
"""
)

st.divider()

st.markdown(
"""
### Chart 2: Attacking Performance Throughout the Season

This chart shows how a selected team's attacking statistics evolve over the course of the
season. After selecting a team in Chart 1, their performance is plotted across matchweeks.

Key interactions:
- Use the **metric dropdown** to switch between goals, shots, shots on target, corners, and fouls.
- Use the **season selector** to view either the 2023-24 or 2024-25 season.
- **Solid blue lines** represent home matches.
- **Dashed orange lines** represent away matches.

All other teams appear as faint gray background lines, providing context for how the selected
team compares to the rest of the league.
"""
)

st.altair_chart(chart_q2_attacking_performance(data["match_long"]), use_container_width=True)
