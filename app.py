"""Premier League 2025-26 dashboard built from match-level CSV data."""

from pathlib import Path

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import plotly.io as pio
import streamlit as st


ROOT = Path(__file__).parent
DEFAULT_DATA = ROOT / "data" / "E0_2526.csv"
PLAYER_DATA = ROOT / "data" / "players_2025_26.csv"
TEAM_MATCH_DATA = ROOT / "data" / "team_match_stats_2025_26.csv"
REQUIRED = {"HomeTeam", "AwayTeam", "FTHG", "FTAG"}
pio.templates.default = "plotly_white"

st.set_page_config(page_title="Premier League 2025–26 | Matchday", page_icon="⚽", layout="wide")
st.markdown("""
<style>
.stApp, [data-testid="stAppViewContainer"], [data-testid="stMain"] { background: #f4f6f3 !important; color: #17221b !important; --text-color: #17221b; --secondary-text-color: #43534a; }
[data-testid="stHeader"] { background: transparent; }
[data-testid="stSidebar"], section[data-testid="stSidebar"] { background: #102b21 !important; --text-color: #f3f5f0; --secondary-text-color: #c8d8ce; }
[data-testid="stSidebar"] *, section[data-testid="stSidebar"] * { color: #f3f5f0 !important; }
[data-testid="stMain"] p, [data-testid="stMain"] label, [data-testid="stMain"] [data-testid="stMarkdownContainer"],
[data-testid="stMain"] [data-testid="stWidgetLabel"], [data-testid="stMain"] [data-testid="stRadio"] label,
[data-testid="stMain"] [data-testid="stSelectbox"] label, [data-testid="stMain"] [data-testid="stMultiSelect"] label,
[data-testid="stMain"] h1, [data-testid="stMain"] h2, [data-testid="stMain"] h3 { color: #17221b !important; }
[data-testid="stMetric"] { background: #ffffff !important; }
[data-testid="stMetricValue"], [data-testid="stMetricLabel"] { color: #17221b !important; }
[data-testid="stMain"] input, [data-testid="stMain"] textarea { color: #17221b !important; }
[data-testid="stMain"] [data-testid="stRadio"] *, [data-testid="stMain"] [data-testid="stSelectbox"] label, [data-testid="stMain"] [data-testid="stMultiSelect"] label { color: #273a30 !important; }
[data-testid="stMain"] div[data-baseweb="select"] > div { background: #ffffff !important; border-color: #9aa99f !important; }
[data-testid="stMain"] div[data-baseweb="select"] * { color: #17221b !important; }
[data-testid="stMain"] [data-baseweb="popover"], [data-testid="stMain"] [role="listbox"] { background: #ffffff !important; }
[data-testid="stMain"] [role="option"] { color: #17221b !important; }
[data-testid="stPlotlyChart"] .xtick text, [data-testid="stPlotlyChart"] .ytick text,
[data-testid="stPlotlyChart"] .gtitle, [data-testid="stPlotlyChart"] .legend text { fill: #34473d !important; }
h1, h2, h3 { letter-spacing: -0.04em; }
.eyebrow { color: #208657; font-size: .75rem; font-weight: 800; letter-spacing: .14em; text-transform: uppercase; }
.hero { background: linear-gradient(120deg,#103b2a,#1b6946); color:white; border-radius:20px; padding:28px 32px; margin-bottom:20px; }
.hero h1 { color: white !important; font-size: 2.35rem; margin: 3px 0; }
.hero p { color:#d2e7d9 !important; margin:0; }
[data-testid="stMetric"] { background:white; padding:16px 18px; border:1px solid #e4e9e3; border-radius:14px; }
[data-testid="stMetricLabel"] { color:#64746a; }
</style>
""", unsafe_allow_html=True)


def read_matches(local_path):
    """Read the local Football-Data.co.uk CSV and retain completed matches."""
    try:
        frame = pd.read_csv(local_path, encoding="latin-1")
    except Exception as exc:
        st.error(f"Could not read that CSV: {exc}")
        st.stop()
    frame.columns = frame.columns.str.strip()
    missing = REQUIRED - set(frame.columns)
    if missing:
        st.error("This file does not look like the expected match CSV. Missing columns: " + ", ".join(sorted(missing)))
        st.stop()
    frame["FTHG"] = pd.to_numeric(frame["FTHG"], errors="coerce")
    frame["FTAG"] = pd.to_numeric(frame["FTAG"], errors="coerce")
    frame = frame.dropna(subset=["HomeTeam", "AwayTeam", "FTHG", "FTAG"]).copy()
    if "Date" in frame:
        frame["Date"] = pd.to_datetime(frame["Date"], dayfirst=True, errors="coerce")
    return frame.reset_index(drop=True)


def make_table(matches):
    stats = {}
    def row(team):
        return stats.setdefault(team, {"Club": team, "MP": 0, "W": 0, "D": 0, "L": 0, "GF": 0, "GA": 0, "Pts": 0})
    for m in matches.itertuples(index=False):
        home, away = row(m.HomeTeam), row(m.AwayTeam)
        hg, ag = int(m.FTHG), int(m.FTAG)
        home["MP"] += 1; away["MP"] += 1
        home["GF"] += hg; home["GA"] += ag
        away["GF"] += ag; away["GA"] += hg
        if hg > ag:
            home["W"] += 1; home["Pts"] += 3; away["L"] += 1
        elif hg < ag:
            away["W"] += 1; away["Pts"] += 3; home["L"] += 1
        else:
            home["D"] += 1; away["D"] += 1; home["Pts"] += 1; away["Pts"] += 1
    table = pd.DataFrame(stats.values())
    table["GD"] = table["GF"] - table["GA"]
    return table.sort_values(["Pts", "GD", "GF", "Club"], ascending=[False, False, False, True]).reset_index(drop=True)


def team_match_log(matches, team):
    games = matches[(matches.HomeTeam == team) | (matches.AwayTeam == team)].copy()
    if "Date" in games and games["Date"].notna().any():
        games = games.sort_values(["Date"], na_position="last")
    is_home = games.HomeTeam.eq(team)
    games["GF"] = games.FTHG.where(is_home, games.FTAG).astype(int)
    games["GA"] = games.FTAG.where(is_home, games.FTHG).astype(int)
    games["Result"] = games.apply(lambda x: "W" if x.GF > x.GA else ("D" if x.GF == x.GA else "L"), axis=1)
    games["Points"] = games.Result.map({"W": 3, "D": 1, "L": 0})
    games["Match"] = range(1, len(games) + 1)
    games["Points so far"] = games.Points.cumsum()
    return games


PLAYER_METRICS = {
    "Goals": "goals",
    "Assists": "goalAssists",
    "Expected goals (xG)": "expectedGoals",
    "Expected assists (xA)": "expectedAssists",
    "Key passes": "keyPassesAttemptAssists",
    "Tackles won": "tacklesWon",
    "Interceptions": "interceptions",
    "Passes (total)": "totalPasses",
    "Successful short passes": "successfulShortPasses",
    "Successful long passes": "successfulLongPasses",
    "Completed short + long passes": "completedShortLongPasses",
    "Duels won": "duelsWon",
    "Minutes played": "timePlayed",
    "Appearances": "appearances",
    "Shots": "totalShots",
    "Shots on target": "shotsOnTargetIncGoals",
    "Successful dribbles": "successfulDribbles",
    "Aerial duels won": "aerialDuelsWon",
    "Clearances": "totalClearances",
    "Blocks": "blocks",
    "Recoveries": "recoveries",
    "Yellow cards": "yellowCards",
    "Red cards": "totalRedCards",
    "Clean sheets": "cleanSheets",
    "Saves": "savesMade",
}


def load_player_stats():
    if not PLAYER_DATA.exists():
        return None
    players = pd.read_csv(PLAYER_DATA)
    players = players[players["season"].astype(str).eq("2025-26")].copy()
    for column in PLAYER_METRICS.values():
        if column in players:
            players[column] = pd.to_numeric(players[column], errors="coerce").fillna(0)
    if {"successfulShortPasses", "successfulLongPasses"}.issubset(players.columns):
        players["completedShortLongPasses"] = players["successfulShortPasses"] + players["successfulLongPasses"]
    if "timePlayed" in players:
        players = players[players["timePlayed"] > 0].copy()
    return players


def load_team_match_stats():
    if not TEAM_MATCH_DATA.exists():
        return None
    team_matches = pd.read_csv(TEAM_MATCH_DATA)
    numeric = ["possessionPercentage", "expectedGoals", "bigChanceCreated", "bigChanceMissed", "totalScoringAtt", "ontargetScoringAtt", "cornerTaken", "accuratePass", "totalPass", "totalTackle", "interception", "totalYelCard", "totalRedCard"]
    for column in numeric:
        if column in team_matches:
            team_matches[column] = pd.to_numeric(team_matches[column], errors="coerce")
    return team_matches


def make_team_comparison(matches, team_matches):
    team_stats = make_table(matches).set_index("Club")
    if team_matches is None:
        return team_stats.reset_index(names="Club")
    aliases = {"A Villa": "Aston Villa", "C Palace": "Crystal Palace", "Man Utd": "Man United", "Spurs": "Tottenham"}
    team_matches = team_matches.copy()
    team_matches["team"] = team_matches["team"].replace(aliases)
    grouped = team_matches.groupby("team")
    totals = {"Avg possession %": grouped["possessionPercentage"].mean(),
              "Expected goals (xG)": grouped["expectedGoals"].sum(),
              "Shots": grouped["totalScoringAtt"].sum(),
              "Shots on target": grouped["ontargetScoringAtt"].sum(),
              "Big chances created": grouped["bigChanceCreated"].sum(),
              "Big chances missed": grouped["bigChanceMissed"].sum(),
              "Corners": grouped["cornerTaken"].sum(),
              "Accurate passes": grouped["accuratePass"].sum(),
              "Tackles": grouped["totalTackle"].sum(),
              "Interceptions": grouped["interception"].sum(),
              "Yellow cards": grouped["totalYelCard"].sum(),
              "Red cards": grouped["totalRedCard"].sum()}
    for label, values in totals.items():
        team_stats[label] = values.reindex(team_stats.index).fillna(0)
    team_stats["Pass accuracy %"] = (grouped["accuratePass"].sum() / grouped["totalPass"].sum() * 100).reindex(team_stats.index).fillna(0)
    home_clean = matches.assign(clean=(matches["FTAG"] == 0)).groupby("HomeTeam")["clean"].sum()
    away_clean = matches.assign(clean=(matches["FTHG"] == 0)).groupby("AwayTeam")["clean"].sum()
    clean_sheets = home_clean.add(away_clean, fill_value=0)
    team_stats["Clean sheets"] = clean_sheets.reindex(team_stats.index).fillna(0)
    return team_stats.reset_index(names="Club")


def comparison_radar(player_rows, selected_labels):
    labels = [label for label in selected_labels if PLAYER_METRICS[label] in player_rows]
    fig = go.Figure()
    colors = ["#3268d8", "#d3407d"]
    for (_, row), color in zip(player_rows.iterrows(), colors):
        pct = [float((players[column] <= row[column]).mean() * 100) if players[column].notna().any() else 0 for column in [PLAYER_METRICS[x] for x in labels]]
        fig.add_trace(go.Scatterpolar(r=pct, theta=labels, fill="toself", name=f"{row['playerName']} · {row['team_name']}", line=dict(color=color), opacity=.78, hovertemplate="%{theta}<br>League percentile: %{r:.0f}<extra></extra>"))
    fig.update_layout(polar=dict(radialaxis=dict(visible=True, range=[0, 100], ticksuffix="%"), bgcolor="#f7f9fc"), paper_bgcolor="white", height=560, margin=dict(l=55, r=55, t=45, b=35), legend=dict(orientation="h", y=-.12), showlegend=True)
    return fig


st.sidebar.title("Premier League")
st.sidebar.caption("2025–26 season")
st.sidebar.markdown("Browse the final table, club form, team metrics, player comparisons and season leaders.")
if DEFAULT_DATA.exists():
    matches = read_matches(DEFAULT_DATA)
else:
    matches = None

sections = ["League table", "Team explorer", "League overview", "Player vs player", "Team vs team", "Important stats"]
section = st.sidebar.radio("Go to", sections)
hero_copy = {
    "League table": ("Final standings", "See how all 20 clubs finished, from the title race through the relegation places."),
    "Team explorer": ("Overview of each club", "Choose a team to explore its results, points progression, record and season totals."),
    "League overview": ("A season in numbers", "380 matches produced 1,045 goals: compare results, scoring and match trends across the league."),
    "Player vs player": ("Compare player profiles", "Choose any two players and compare season totals with a league-percentile radar."),
    "Team vs team": ("Compare clubs", "Compare possession, expected goals, shots, chances, passing accuracy and defensive work."),
    "Important stats": ("Who led the league?", "Explore team and player leaders in scoring, creation, defending and other season stats."),
}
hero_title, hero_description = hero_copy[section]
st.markdown(f'<div class="hero"><div class="eyebrow" style="color:#a8dfbd">Premier League · 2025–26</div><h1>{hero_title}</h1><p>{hero_description}</p></div>', unsafe_allow_html=True)

if matches is None:
    st.error("The 2025–26 match dataset is missing from the project’s data folder.")
    st.stop()

if matches.empty:
    st.error("No completed matches were found in this CSV.")
    st.stop()

table = make_table(matches)
total_goals = int(matches.FTHG.sum() + matches.FTAG.sum())
home_wins = int((matches.FTHG > matches.FTAG).sum())
draws = int((matches.FTHG == matches.FTAG).sum())
away_wins = int((matches.FTHG < matches.FTAG).sum())
c1, c2, c3, c4 = st.columns(4)
c1.metric("Matches played", f"{len(matches):,}")
c2.metric("Goals scored", f"{total_goals:,}")
c3.metric("Goals per match", f"{total_goals / len(matches):.2f}")
c4.metric("Home wins", f"{home_wins / len(matches):.0%}")

if section == "League table":
    st.subheader("Final league table")
    display = table.copy()
    display.insert(0, "#", range(1, len(display) + 1))
    st.dataframe(display, hide_index=True, width="stretch", height=710,
                 column_config={"Pts": st.column_config.NumberColumn("Points", help="3 for a win, 1 for a draw"), "GD": st.column_config.NumberColumn("Goal difference", format="%+d")})
    fig = px.bar(table.sort_values("Pts"), x="Pts", y="Club", orientation="h", color="Pts", color_continuous_scale=["#b4d8c1", "#167347"], text="Pts", title="Points earned")
    fig.update_layout(coloraxis_showscale=False, height=760, margin=dict(l=10,r=10,t=55,b=10), plot_bgcolor="white", paper_bgcolor="white", xaxis_title="Points", yaxis_title="")
    st.plotly_chart(fig, width="stretch")

elif section == "Team explorer":
    team = st.selectbox("Choose a club", table.Club.tolist(), index=0)
    club = table.loc[table.Club.eq(team)].iloc[0]
    log = team_match_log(matches, team)
    st.subheader(team)
    a, b, c, d = st.columns(4)
    a.metric("League position", f"{table.index[table.Club.eq(team)][0] + 1}")
    b.metric("Points", int(club.Pts)); c.metric("Goals scored", int(club.GF)); d.metric("Goal difference", f"{club.GD:+.0f}")
    left, right = st.columns([1.35, 1])
    with left:
        fig = px.line(log, x="Match", y="Points so far", markers=True, title="Cumulative points by match played")
        fig.update_traces(line_color="#168052", marker_color="#168052")
        fig.update_layout(plot_bgcolor="white", paper_bgcolor="white", yaxis_title="Points", xaxis_title="Match played")
        st.plotly_chart(fig, width="stretch")
    with right:
        result_counts = log.Result.value_counts().reindex(["W", "D", "L"], fill_value=0).rename_axis("Result").reset_index(name="Matches")
        fig = px.bar(result_counts, x="Result", y="Matches", color="Result", color_discrete_map={"W":"#188653", "D":"#d7a72e", "L":"#b7504b"}, title="Wins, draws and losses", text="Matches")
        fig.update_layout(showlegend=False, plot_bgcolor="white", paper_bgcolor="white")
        st.plotly_chart(fig, width="stretch")
    with st.expander("Match results"):
        shown = log.copy()
        shown["Fixture"] = shown.HomeTeam + " " + shown.FTHG.astype(str) + "–" + shown.FTAG.astype(str) + " " + shown.AwayTeam
        cols = [c for c in ["Date", "Fixture", "Result", "Points so far"] if c in shown]
        st.dataframe(shown[cols], hide_index=True, width="stretch")

elif section == "League overview":
    st.subheader("How the league played")
    left, right = st.columns(2)
    with left:
        result_data = pd.DataFrame({"Result": ["Home win", "Draw", "Away win"], "Matches": [home_wins, draws, away_wins]})
        fig = px.pie(result_data, names="Result", values="Matches", hole=.58, color="Result", color_discrete_map={"Home win":"#167347", "Draw":"#d7a72e", "Away win":"#536e9b"}, title="Match outcomes")
        fig.update_layout(paper_bgcolor="white")
        st.plotly_chart(fig, width="stretch")
    with right:
        totals = table.sort_values("GF", ascending=True)
        fig = px.bar(totals, x="GF", y="Club", orientation="h", title="Goals scored by all 20 clubs", color="GF", color_continuous_scale=["#b4d8c1", "#167347"], text="GF")
        fig.update_traces(textposition="outside", cliponaxis=False, hovertemplate="%{y}<br>Goals: %{x}<extra></extra>")
        fig.update_layout(coloraxis_showscale=False, height=740, margin=dict(l=12,r=35,t=60,b=45), plot_bgcolor="white", paper_bgcolor="white", xaxis_title="Goals", yaxis_title="", yaxis={"categoryorder":"total ascending"})
        st.plotly_chart(fig, width="stretch")
    totals_goals = matches.assign(TotalGoals=matches.FTHG + matches.FTAG)
    highest_scoring = totals_goals.loc[totals_goals.TotalGoals.idxmax()]
    margin = (matches.FTHG - matches.FTAG).abs()
    biggest_wins = matches.loc[margin.eq(margin.max())]
    st.markdown("### Season records")
    record_a, record_b = st.columns(2)
    record_a.metric("Most goals in one match", f"{int(highest_scoring.FTHG)}–{int(highest_scoring.FTAG)}")
    record_a.caption(f"{highest_scoring.HomeTeam} vs {highest_scoring.AwayTeam} · {highest_scoring.Date:%d %b %Y}")
    tied_fixtures = " · ".join(f"{row.HomeTeam} {int(row.FTHG)}–{int(row.FTAG)} {row.AwayTeam}" for row in biggest_wins.itertuples())
    record_b.metric("Largest winning margin", f"{int(margin.max())} goals")
    record_b.caption(f"Tied fixtures: {tied_fixtures}")
    optional = [("HS", "AS", "Shots"), ("HC", "AC", "Corners"), ("HY", "AY", "Yellow cards"), ("HR", "AR", "Red cards")]
    available = [(h, a, label) for h, a, label in optional if h in matches and a in matches]
    if available:
        choice = st.selectbox("Compare match stats", [x[2] for x in available])
        home_col, away_col, _ = next(x for x in available if x[2] == choice)
        h_total = pd.to_numeric(matches[home_col], errors="coerce").sum()
        a_total = pd.to_numeric(matches[away_col], errors="coerce").sum()
        st.caption(f"Home teams: {h_total:,.0f} · Away teams: {a_total:,.0f} across the season")
        plot = pd.DataFrame({"Side": ["Home", "Away"], "Total": [h_total, a_total]})
        fig = px.bar(plot, x="Side", y="Total", color="Side", text_auto=True, title=f"Total {choice.lower()}")
        fig.update_layout(showlegend=False, plot_bgcolor="white", paper_bgcolor="white")
        st.plotly_chart(fig, width="stretch")

players = load_player_stats()
team_match_stats = load_team_match_stats()

if section == "Player vs player":
    st.subheader("Player vs player")
    if players is None or players.empty:
        st.error("The player season CSV is missing. Add data/players_2025_26.csv to enable player comparisons.")
    else:
        players = players.dropna(subset=["playerName", "team_name"]).copy()
        players = players.sort_values("timePlayed", ascending=False)
        players["selection"] = players["playerName"].astype(str) + " — " + players["team_name"].astype(str)
        player_choices = players["selection"].tolist()
        left, right = st.columns(2)
        with left:
            p1 = st.selectbox("Player 1", player_choices, index=0, key="p1_202526")
        with right:
            p2_index = min(1, len(player_choices) - 1)
            p2 = st.selectbox("Player 2", player_choices, index=p2_index, key="p2_202526")
        stat_labels = [name for name, column in PLAYER_METRICS.items() if column in players]
        selected_stats = st.multiselect("Stats to compare", stat_labels, default=["Goals", "Assists", "Key passes", "Tackles won", "Passes (total)", "Minutes played"])
        selected = players[players.selection.isin([p1, p2])].drop_duplicates("selection").set_index("selection").reindex([p1, p2]).dropna(subset=["playerName"]).reset_index()
        st.markdown("**Statistical comparison**")
        if selected_stats:
            table = selected[["playerName", "team_name"]].rename(columns={"playerName":"Player", "team_name":"Club"}).copy()
            for label in selected_stats:
                table[label] = selected[PLAYER_METRICS[label]].round(1).values
            st.dataframe(table, hide_index=True, width="stretch")
            if len(selected) == 2:
                st.markdown("**Visual comparison · league percentile**")
                st.plotly_chart(comparison_radar(selected, selected_stats), width="stretch")
                st.caption("Percentiles compare each selected player with all players in the season dataset. The table shows raw season totals.")
        else:
            st.info("Select at least one stat to compare.")
        st.caption("Player data: [Premier-League-Stats](https://github.com/imadeddine-belkat/Premier-League-Stats), an unofficial academic dataset based on Premier League / PulseLive feeds. Player big-chance-missed totals are not included in the source data.")

elif section == "Team vs team":
    st.subheader("Team vs team")
    if team_match_stats is None or team_match_stats.empty:
        st.error("The team match-stats dataset is missing from the project’s data folder.")
    else:
        team_stats = make_team_comparison(matches, team_match_stats).set_index("Club")
        choices = team_stats.index.tolist()
        a, b = st.columns(2)
        with a:
            team_a = st.selectbox("Team 1", choices, index=0, key="team_a")
        with b:
            team_b = st.selectbox("Team 2", choices, index=min(1, len(choices)-1), key="team_b")
        metrics = ["MP", "W", "D", "L", "Pts", "GF", "GA", "GD"] + [c for c in ["Clean sheets", "Avg possession %", "Expected goals (xG)", "Shots", "Shots on target", "Big chances created", "Big chances missed", "Corners", "Accurate passes", "Pass accuracy %", "Tackles", "Interceptions", "Yellow cards", "Red cards"] if c in team_stats]
        default_metrics = [m for m in ["Pts", "GF", "GD", "Clean sheets", "Avg possession %", "Expected goals (xG)", "Shots", "Big chances created", "Pass accuracy %"] if m in metrics]
        chosen = st.multiselect("Stats to compare", metrics, default=default_metrics, key="team_metrics")
        if chosen:
            result = team_stats.loc[[team_a, team_b], chosen].T
            result.columns = [team_a, team_b]
            st.dataframe(result, width="stretch")
        else:
            st.info("Select at least one stat to compare.")
        st.caption("Match results: [Football-Data.co.uk](https://www.football-data.co.uk/englandm.php). Team events: [Premier-League-Stats](https://github.com/imadeddine-belkat/Premier-League-Stats), based on Premier League / PulseLive feeds.")

elif section == "Important stats":
    st.subheader("Important stats")
    view = st.radio("Leaderboard", ["Teams", "Players"], horizontal=True)
    if view == "Teams":
        team_stats = make_team_comparison(matches, team_match_stats) if team_match_stats is not None else make_table(matches)
        team_metric_options = {"Most points":"Pts", "Most goals scored":"GF", "Fewest goals conceded":"GA", "Best goal difference":"GD", "Most clean sheets":"Clean sheets"}
        if team_match_stats is not None:
            team_metric_options.update({"Most expected goals":"Expected goals (xG)", "Most shots":"Shots", "Most big chances created":"Big chances created", "Most big chances missed":"Big chances missed", "Highest average possession":"Avg possession %", "Most accurate passes":"Accurate passes", "Best pass accuracy":"Pass accuracy %", "Most tackles":"Tackles", "Most corners":"Corners"})
        metric_label = st.selectbox("Team stat", list(team_metric_options))
        metric = team_metric_options[metric_label]
        ascending = metric == "GA"
        ranked = team_stats.sort_values(metric, ascending=ascending).head(10).sort_values(metric, ascending=ascending)
        fig = px.bar(ranked, x=metric, y="Club", orientation="h", text=metric, title=metric_label, color=metric, color_continuous_scale=["#b4d8c1", "#167347"])
        fig.update_layout(coloraxis_showscale=False, plot_bgcolor="white", paper_bgcolor="white", xaxis_title=metric_label, yaxis_title="")
        st.plotly_chart(fig, width="stretch")
        st.dataframe(ranked[["Club", metric]].sort_values(metric, ascending=ascending), hide_index=True, width="stretch")
    else:
        if players is None or players.empty:
            st.error("The player season CSV is missing. Add data/players_2025_26.csv to enable player leaderboards.")
        else:
            player_metrics = {"Most goals":"goals", "Most assists":"goalAssists", "Most chances created (key passes)":"keyPassesAttemptAssists", "Most tackles won":"tacklesWon", "Most interceptions":"interceptions", "Most passes (total)":"totalPasses", "Most completed short + long passes":"completedShortLongPasses", "Most shots":"totalShots", "Most expected goals":"expectedGoals", "Most expected assists":"expectedAssists", "Most successful dribbles":"successfulDribbles", "Most minutes played":"timePlayed", "Most clean sheets":"cleanSheets", "Most saves":"savesMade"}
            label = st.selectbox("Player stat", list(player_metrics))
            metric = player_metrics[label]
            ranked = players.sort_values(metric, ascending=False).head(10).sort_values(metric)
            fig = px.bar(ranked, x=metric, y="playerName", orientation="h", color="team_name", text=metric, hover_data=["team_name", "position"], title=label)
            fig.update_layout(plot_bgcolor="white", paper_bgcolor="white", xaxis_title=label, yaxis_title="Player", legend_title="Club")
            st.plotly_chart(fig, width="stretch")
            st.dataframe(ranked[["playerName", "team_name", metric]].sort_values(metric, ascending=False).rename(columns={"playerName":"Player", "team_name":"Club"}), hide_index=True, width="stretch")
    st.caption("Match results: [Football-Data.co.uk](https://www.football-data.co.uk/englandm.php). Team events and player data: [Premier-League-Stats](https://github.com/imadeddine-belkat/Premier-League-Stats). The player totals are an unofficial season-stat archive.")

st.divider()
st.caption("Data credits: match results from [Football-Data.co.uk](https://www.football-data.co.uk/englandm.php); player totals and team match events from [imadeddine-belkat/Premier-League-Stats](https://github.com/imadeddine-belkat/Premier-League-Stats), based on Premier League / PulseLive feeds. Unofficial, non-commercial academic showcase; not affiliated with the Premier League. Visualizations use free Streamlit and Plotly.")
