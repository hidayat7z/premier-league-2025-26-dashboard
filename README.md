# Premier League 2025–26 Dashboard

I started this project as a college project about Premier League data analysis, then came back to it to explore the 2025–26 season. I built this interactive dashboard with Python, Streamlit, pandas, and Plotly. It brings match results, team metrics, and player statistics together so fans can explore the season and compare clubs and players.

## What’s inside

- Final league table and club points chart
- Club explorer with match results, form, and points progression
- League overview with outcomes, goals scored by every club, match statistics, and season records
- Player comparisons with selectable stats and a league-percentile radar chart
- Team comparisons using relevant team metrics such as possession, expected goals, shots, chances, passing accuracy, and defensive actions
- Team and player leaderboards for stats including goals, assists, xG, xA, chances created, and big chances missed

## Run it locally

You’ll need Python 3.10 or newer. In VS Code, open this project folder, then use **Terminal → New Terminal**:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

For Windows PowerShell, activate the environment with:

```powershell
.venv\Scripts\Activate.ps1
```

Streamlit will print a local URL, usually `http://localhost:8501`, and open the dashboard in your browser. Keep the terminal running while you use it; press `Ctrl+C` to stop the app.

## Deploy with Streamlit Community Cloud

The app is designed to run on Streamlit Community Cloud’s free tier. Push the repository to GitHub with `app.py`, `requirements.txt`, and the CSV files in `data/`. In [Streamlit Community Cloud](https://docs.streamlit.io/deploy/streamlit-community-cloud/deploy-your-app/deploy), create an app, select your repository and branch, and set the app file to `app.py`.

The app reads the included CSVs locally at runtime; it does not require an API key or paid service. A public GitHub repository makes its code and bundled data publicly downloadable, so review the data-use notes below before publishing or deploying it.

## Data sources and credits

- Match results and match-level statistics come from [Football-Data.co.uk](https://www.football-data.co.uk/englandm.php).
- Player season totals and team match events come from [Premier-League-Stats](https://github.com/imadeddine-belkat/Premier-League-Stats) by imadeddine-belkat. The repository describes its data as based on Premier League / PulseLive feeds. It is an unofficial dataset and is not endorsed by the Premier League.
- The dashboard uses [Streamlit](https://streamlit.io/) for the app and [Plotly](https://plotly.com/python/) for interactive charts.

Please retain these credits. Football-Data.co.uk describes its free data as intended for personal or academic research; the player-data repository describes educational and analytical use. I’m sharing this as a non-commercial academic project, not an official Premier League product. Check the source terms and obtain any additional rights needed before commercial use or redistribution beyond those terms.

Some player metrics, including big chances missed, are not provided in the player dataset, so that leaderboard is available only for teams where team match-event data supports it. Club logos and player photos are not included because their reuse rights are unclear.
