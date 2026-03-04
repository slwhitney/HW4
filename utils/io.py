from __future__ import annotations

import pandas as pd
import streamlit as st
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]  # .../hw4


def compute_standings(df: pd.DataFrame) -> pd.DataFrame:
    records = []
    for _, row in df.iterrows():
        if row["FTHG"] > row["FTAG"]:
            h_pts, a_pts = 3, 0
        elif row["FTHG"] == row["FTAG"]:
            h_pts, a_pts = 1, 1
        else:
            h_pts, a_pts = 0, 3

        records.append(
            {
                "team": row["HomeTeam"],
                "season": row["season"],
                "gf": row["FTHG"],
                "ga": row["FTAG"],
                "pts": h_pts,
                "wins": 1 if h_pts == 3 else 0,
            }
        )
        records.append(
            {
                "team": row["AwayTeam"],
                "season": row["season"],
                "gf": row["FTAG"],
                "ga": row["FTHG"],
                "pts": a_pts,
                "wins": 1 if a_pts == 3 else 0,
            }
        )

    team_df = pd.DataFrame(records)

    agg = (
        team_df.groupby(["team", "season"])
        .agg(points=("pts", "sum"), wins=("wins", "sum"), gf=("gf", "sum"), ga=("ga", "sum"))
        .reset_index()
    )
    agg["goal_diff"] = agg["gf"] - agg["ga"]
    agg["position"] = (
        agg.groupby("season")["points"].rank(ascending=False, method="min").astype(int)
    )
    return agg


@st.cache_data
def load_prepped_data() -> dict[str, pd.DataFrame]:
    # --- load ---
    df_2324 = pd.read_csv(ROOT / "data" / "season1.csv")
    df_2425 = pd.read_csv(ROOT / "data" / "season2.csv")

    df_2324["season"] = "2023-24"
    df_2425["season"] = "2024-25"

    matches = pd.concat([df_2324, df_2425], ignore_index=True)

    # --- standings ---
    standings = compute_standings(matches)

    # --- match-level long format ---
    home_cols = {
        "season": "season",
        "Date": "date",
        "HomeTeam": "team",
        "AwayTeam": "opponent",
        "FTHG": "goals",
        "HS": "shots",
        "HST": "shots_on_target",
        "HC": "corners",
        "HF": "fouls",
    }
    away_cols = {
        "season": "season",
        "Date": "date",
        "AwayTeam": "team",
        "HomeTeam": "opponent",
        "FTAG": "goals",
        "AS": "shots",
        "AST": "shots_on_target",
        "AC": "corners",
        "AF": "fouls",
    }

    home_df = matches[list(home_cols.keys())].rename(columns=home_cols).copy()
    home_df["venue"] = "Home"
    away_df = matches[list(away_cols.keys())].rename(columns=away_cols).copy()
    away_df["venue"] = "Away"

    match_long = pd.concat([home_df, away_df], ignore_index=True)
    match_long["date"] = pd.to_datetime(match_long["date"], dayfirst=True)
    match_long = match_long.sort_values(["season", "team", "date"])
    match_long["matchweek"] = match_long.groupby(["season", "team"]).cumcount() + 1

    # --- home/away aggregated ---
    home_agg = (
        matches.groupby(["season", "HomeTeam"])
        .agg(
            goals=("FTHG", "sum"),
            wins=("FTHG", lambda x: (x > matches.loc[x.index, "FTAG"]).sum()),
            points=(
                "FTHG",
                lambda x: (
                    (x > matches.loc[x.index, "FTAG"]).sum() * 3
                    + (x == matches.loc[x.index, "FTAG"]).sum()
                ),
            ),
        )
        .reset_index()
        .rename(columns={"HomeTeam": "team"})
    )
    home_agg["venue"] = "Home"

    away_agg = (
        matches.groupby(["season", "AwayTeam"])
        .agg(
            goals=("FTAG", "sum"),
            wins=("FTAG", lambda x: (x > matches.loc[x.index, "FTHG"]).sum()),
            points=(
                "FTAG",
                lambda x: (
                    (x > matches.loc[x.index, "FTHG"]).sum() * 3
                    + (x == matches.loc[x.index, "FTHG"]).sum()
                ),
            ),
        )
        .reset_index()
        .rename(columns={"AwayTeam": "team"})
    )
    away_agg["venue"] = "Away"

    home_away = pd.concat([home_agg, away_agg], ignore_index=True)

    # --- match-level goals data ---
    goals_df = matches[["season", "Date", "HomeTeam", "AwayTeam", "FTHG", "FTAG", "Referee"]].copy()
    goals_df["total_goals"] = goals_df["FTHG"] + goals_df["FTAG"]
    goals_df["goal_diff"] = goals_df["FTHG"] - goals_df["FTAG"]
    goals_df["match_label"] = (
        goals_df["HomeTeam"] + " vs " + goals_df["AwayTeam"] + " (" + goals_df["season"] + ")"
    )

    # --- referee stats ---
    ref_df = matches[["season", "Referee", "HY", "AY", "HR", "AR", "HF", "AF"]].copy()
    ref_df["yellow_cards"] = ref_df["HY"] + ref_df["AY"]
    ref_df["red_cards"] = ref_df["HR"] + ref_df["AR"]
    ref_df["total_fouls"] = ref_df["HF"] + ref_df["AF"]

    ref_agg = (
        ref_df.groupby(["season", "Referee"])
        .agg(
            matches_ref=("yellow_cards", "count"),
            avg_yellows=("yellow_cards", "mean"),
            avg_reds=("red_cards", "mean"),
            avg_fouls=("total_fouls", "mean"),
        )
        .reset_index()
    )
    ref_agg["avg_yellows"] = ref_agg["avg_yellows"].round(2)
    ref_agg["avg_reds"] = ref_agg["avg_reds"].round(2)
    ref_agg["avg_fouls"] = ref_agg["avg_fouls"].round(2)

    ref_match_df = matches[
        ["season", "Date", "HomeTeam", "AwayTeam", "Referee", "HY", "AY", "HR", "AR", "HF", "AF"]
    ].copy()
    ref_match_df["yellow_cards"] = ref_match_df["HY"] + ref_match_df["AY"]
    ref_match_df["red_cards"] = ref_match_df["HR"] + ref_match_df["AR"]
    ref_match_df["total_fouls"] = ref_match_df["HF"] + ref_match_df["AF"]
    ref_match_df["match_label"] = ref_match_df["HomeTeam"] + " vs " + ref_match_df["AwayTeam"]

    return {
        "matches": matches,
        "standings": standings,
        "match_long": match_long,
        "home_away": home_away,
        "goals_df": goals_df,
        "ref_agg": ref_agg,
        "ref_match_df": ref_match_df,
    }
