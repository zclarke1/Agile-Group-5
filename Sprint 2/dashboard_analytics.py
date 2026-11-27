"""Dashboard-only calculations. Original Sprint 1 analytics are unchanged."""
import numpy as np
import pandas as pd

RATES = {
    'Goals_Per_Appearance': ('Goals', 'Appearances'),
    'Assists_Per_Appearance': ('Assists', 'Appearances'),
    'Shooting_Accuracy': ('Shots_on_target', 'Shots'),
    'Offsides_Per_Appearance': ('Offsides', 'Appearances'),
    'Saves_Per_Appearance': ('Saves', 'Appearances'),
    'Clean_Sheets_Per_Appearance': ('Clean_sheets', 'Appearances'),
    'Goals_Conceded_Per_Appearance': ('Goals_conceded', 'Appearances'),
    'Tackles_Per_Appearance': ('Tackles', 'Appearances'),
    'Interceptions_Per_Appearance': ('Interceptions', 'Appearances'),
    'Clearances_Per_Appearance': ('Clearances', 'Appearances'),
    'Chances_Created_Per_Appearance': ('Chances_created', 'Appearances'),
}
WEIGHTS = {
    'Forward': {'Goals_Per_Appearance': .6, 'Shooting_Accuracy': .3, 'Offsides_Per_Appearance': -.1},
    'Goalkeeper': {'Saves_Per_Appearance': .5, 'Clean_Sheets_Per_Appearance': .3, 'Goals_Conceded_Per_Appearance': -.2},
    'Midfielder': {'Assists_Per_Appearance': .4, 'Goals_Per_Appearance': .25, 'Tackles_Per_Appearance': .2, 'Interceptions_Per_Appearance': .15},
    'Defender': {'Tackles_Per_Appearance': .4, 'Interceptions_Per_Appearance': .35, 'Clearances_Per_Appearance': .25},
}
PERCENT = {'Shooting_accuracy', 'Shooting_Accuracy', 'Team_Shooting_Accuracy', 'Save_Percentage'}
TEXT = {'Name','Club','Position','Nationality','Jersey_Number','Player_ID','ID','PlayerID'}

def label(column):
    return column.replace('_', ' ').title().replace('Id', 'ID')

def ratio(a, b):
    return a.div(b.where(b > 0)).replace([np.inf, -np.inf], np.nan)

def enrich(df):
    df = df.copy().reset_index(drop=True)
    for key, (a,b) in RATES.items():
        if {a,b} <= set(df):
            df[key] = ratio(pd.to_numeric(df[a], errors='coerce'), pd.to_numeric(df[b], errors='coerce'))
    if 'Shooting_Accuracy' not in df and 'Shooting_accuracy' in df:
        df['Shooting_Accuracy'] = df['Shooting_accuracy']
    if 'Shots_faced' in df and 'Saves' in df:
        df['Save_Percentage'] = ratio(df['Saves'],df['Shots_faced'])
    return df.replace([np.inf,-np.inf],np.nan)

def numeric_metrics(df):
    return [c for c in df.select_dtypes(include='number') if c not in TEXT and df[c].notna().any() and not c.startswith('_')]

def filter_players(df, position='All positions', club='All clubs', search='', minimum=0):
    out = df.copy()
    if position != 'All positions': out = out[out['Position'].eq(position)]
    if club != 'All clubs': out = out[out['Club'].eq(club)]
    if search.strip(): out = out[out['Name'].astype('string').str.contains(search.strip(), case=False, regex=False, na=False)]
    if minimum and 'Appearances' in out: out = out[out['Appearances'].ge(minimum)]
    return out

def sorted_rows(df, metric, limit=10, ascending=False):
    return df.dropna(subset=[metric]).sort_values(metric, ascending=ascending, kind='stable').head(limit).copy()

def position_scores(df, position, min_games=20):
    """Calculate on the full eligible position cohort, before user filters."""
    weights = WEIGHTS.get(position, {})
    players = df[df['Position'].eq(position)].copy()
    required = ['Appearances', *weights]
    missing = [c for c in required if c not in players or not players[c].notna().any()]
    if not weights or missing:
        return players.iloc[0:0].assign(Position_Score=np.nan), missing
    players = players[players['Appearances'].ge(min_games)].dropna(subset=list(weights)).copy()
    if len(players) < 2:
        return players.iloc[0:0].assign(Position_Score=np.nan), []
    score = pd.Series(0., index=players.index)
    for col, weight in weights.items():
        v = players[col].astype(float)
        std = v.std(ddof=0)
        z = (v-v.mean()) / std if std > 0 else pd.Series(0., index=v.index)
        score += weight*z
    players['Position_Score'] = score
    return players, []

def team_stats(df):
    required = {'Club','Shots','Shots_on_target'}
    if not required <= set(df): return pd.DataFrame()
    out = df.dropna(subset=list(required)).groupby('Club', as_index=False)[['Shots','Shots_on_target']].sum()
    out['Team_Shooting_Accuracy'] = ratio(out['Shots_on_target'],out['Shots'])
    return out

def display_values(df):
    out = df.copy()
    for c in out.columns:
        if c in PERCENT: out[c] = out[c] * 100
    return out

def metric_label(c):
    if c == 'Shooting_accuracy': return 'Stored Shooting Accuracy (%)'
    return label(c) + (' (%)' if c in PERCENT else '')
