# Premier League 2025–26 analysis

A free interactive dashboard for exploring the completed 2025/26 Premier League season. It is built with Python, Streamlit, pandas, and Plotly, so you can run it locally in VS Code or deploy it on Streamlit Community Cloud.

## Get the match data

The match, player, and team match-stat CSVs are included in `data/`. The dashboard reads these project datasets directly; it has no upload control or external runtime data fetch. The league table is derived from final scores (3 points for a win, 1 for a draw); betting odds in the source match file are not used.


## Run in VS Code

1. Open this folder in VS Code and install the **Python** extension if prompted.
2. Open **Terminal → New Terminal** and create an environment:

   ```bash
   python3 -m venv .venv
   ```

3. Activate it:

   ```bash
   source .venv/bin/activate
   ```

   On Windows PowerShell use `.venv\\Scripts\\Activate.ps1`.

4. Install the packages:

   ```bash
   python -m pip install -r requirements.txt
   ```

5. Start the dashboard:

   ```bash
   python -m streamlit run app.py
   ```

Streamlit opens the dashboard in your browser, usually at `http://localhost:8501`. Keep the terminal open while using it; press `Ctrl+C` there to stop the app.

## Deploy for free

Streamlit Community Cloud currently offers free app hosting. Push this project, including all three CSVs in `data/`, to a GitHub repository. Then create an app in [Streamlit Community Cloud](https://docs.streamlit.io/deploy/streamlit-community-cloud/deploy-your-app/deploy), selecting that repository, branch, and `app.py`. The repository and its data files will be public if you use a public GitHub repository.

## What you can explore

- Final league table and points chart
- Club explorer with cumulative points, W/D/L record, and match results
- League outcome, goals scored by all 20 clubs, match statistics, and season records
- Player vs player comparison with raw stats and a radar chart using league percentiles
- Team vs team comparison in a statistical table
- Team and player leaderboards for goals, assists, key passes, xG, xA, possession, big chances missed, tackles, and more

## Data credits

- Match results and match-level statistics: [Football-Data.co.uk](https://www.football-data.co.uk/englandm.php).
- Player season totals and team match events: [Premier-League-Stats by imadeddine-belkat](https://github.com/imadeddine-belkat/Premier-League-Stats), based on Premier League / PulseLive feeds. This is an unofficial dataset, not endorsed by the Premier League.
- Charting and app tools: Streamlit and Plotly, both free to use.

The data sources are free to download, but their use terms are limited: the player-data repository describes educational/analytical use, and Football-Data.co.uk says its free CSV data are intended for personal or academic research, not commercial products. Keep the on-page credits and use this as a non-commercial academic showcase unless you obtain broader rights. Public social sharing for the college project is fine only within those terms; do not monetize it or present it as an official Premier League product.

The player season file does not contain player big-chance-missed totals. The app provides that leaderboard for teams, using team match-event statistics, rather than estimating player values.

No paid logo or player-photo service is used. Club marks and player headshots are not included because reuse rights and reliable free hosting terms are unclear; the app uses names and club labels instead.

Retired 2020–21 experiments remain on this computer for reference, but `.gitignore` excludes their code and datasets from the clean GitHub project.
