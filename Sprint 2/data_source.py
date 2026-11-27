"""Read the existing pipeline or a user-specified SQL Server. No SQL writes."""
from pathlib import Path
import sys
import pandas as pd
ROOT = Path(__file__).resolve().parent
if str(ROOT) not in sys.path: sys.path.insert(0, str(ROOT))

SNAPSHOTS = {
    'Top forwards': 'top_10_forwards.csv',
    'Top goalkeepers': 'top_10_goalies.csv',
    'Goals per appearance': 'top_10_scorers_per_game.csv',
    'Shooting accuracy': 'top_10_shooting_accuracy.csv',
    'Team shooting accuracy': 'team_shooting_accuracy.csv',
}

def load_sql(server=r'SPENCER\SQLSERVER', database='FootballAnalytics', driver='ODBC Driver 17 for SQL Server'):
    from Pipeline.SQL_Pipeline import get_data, prepare_numeric
    if (server, database, driver) == (r'SPENCER\SQLSERVER','FootballAnalytics','ODBC Driver 17 for SQL Server'):
        df, _ = get_data()
    else:
        import pyodbc
        def brace(value): return '{' + value.replace('}', '}}') + '}'
        conn = pyodbc.connect(f'DRIVER={brace(driver)};SERVER={brace(server)};DATABASE={brace(database)};Trusted_Connection=yes;TrustServerCertificate=yes;', timeout=5)
        try: df = pd.read_sql('SELECT * FROM dbo.Players', conn)
        finally: conn.close()
        df, _ = prepare_numeric(df)
    missing = {'Name','Club','Position'} - set(df)
    if missing: raise ValueError('Missing required columns: ' + ', '.join(sorted(missing)))
    return df

def load_snapshot(name):
    return pd.read_csv(ROOT / SNAPSHOTS[name])
