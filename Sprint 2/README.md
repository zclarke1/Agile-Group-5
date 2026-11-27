# Football Analytics | Sprint 2 dashboard

Standalone Streamlit dashboard. All Sprint 1 files, tests and exports remain unchanged. No betting, external APIs or database writes.

## Windows / VS Code setup

Open the **Sprint 1** folder in VS Code, then in its PowerShell terminal:

```powershell
cd "Sprint 2 Dashboard"
python -m venv .venv
& .\.venv\Scripts\python.exe -m pip install -r requirements.txt
& .\.venv\Scripts\python.exe -m streamlit run app.py --server.address 127.0.0.1
```

Open http://localhost:8501 if the browser does not open automatically. Use the last command every time you reopen the dashboard. Stop with Ctrl+C. Run from the dashboard folder so the Streamlit theme is loaded. If Python 3.14 has dependency installation issues, use Python 3.12 or 3.13 (e.g. `py -3.13 -m venv .venv`).

## Connect to SQL Server

The default configuration calls the existing `Pipeline/SQL_Pipeline.py` `get_data()` function: instance `SPENCER\SQLSERVER`, database `FootballAnalytics`, `dbo.Players`, Windows integrated authentication, ODBC Driver 17. Install the Microsoft ODBC Driver for SQL Server on the machine running the Python app (the pip `pyodbc` package alone does not install the system driver). Start SQL Server and make sure the Windows account can read the table. On a different computer, enter its reachable instance name, database and installed driver in the sidebar. Non-default settings perform the same SELECT and reuse `prepare_numeric()` without changing Sprint 1. SQL data is cached for five minutes; use Refresh database to reload. No changes to the original pipeline are necessary.

A SQL script or CSV is not a running database: if your teammate only has those files, they must import them into a SQL Server instance or obtain access to the shared server. The supplied ZIP does not include the SQL backup, import script, or complete source CSVs.

Choose **Sprint 1 CSV preview** to explore the five existing exported lists without SQL. These are partial snapshots, not a replacement for the full database. Preview results are sorted/filtered from each exported file separately, not recomputed or combined into a fabricated full dataset.

## Views

- Player rankings: choose a statistic, position, club, search text, minimum appearances, order and number of rows; chart and table update together. Shooting accuracy defaults to at least 20 shots.
- Player search & comparison: select one or more matching records and compare the same statistic; all available stats are also listed.
- Position rankings: standardized weighted scores within each position. Forward and goalkeeper weights follow Sprint 1; midfield and defender weights are proposed, not yet agreed. Missing required stats are reported rather than replaced with zeros. Scores use the full eligible position cohort before club/name filters. At least two complete eligible records are required. A constant metric contributes zero. Forward rankings explicitly exclude midfielders, unlike the supplied Sprint 1 output which included one. Scores are not comparable across positions.
- Goalkeepers: saves, clean sheets, goals conceded and other available metrics. Save percentage is only calculated if `Shots_faced` and `Saves` are present; the uploaded exports do not verify that column. Do not infer actual shots faced from saves plus goals conceded.
- Team shooting accuracy: club totals, shots on target / total shots (as in Sprint 1).

Calculated shooting accuracy uses shots on target divided by shots; the stored SQL shooting accuracy may differ because of rounding or source definitions. Both are labelled separately. Percent fields display as percentages; exported dashboard tables contain displayed values. Missing values remain missing. Data are the historical records in SQL, not live football scores or game-by-game logs.

## Tests

Run `python -m unittest -v test_dashboard` from this folder (or use `.venv` Python). Tests cover filters, sorting, position scoring, missing values, ratios and the original CSV exports. They use synthetic player rows, not a live SQL instance. Existing Sprint 1 tests are unmodified.
