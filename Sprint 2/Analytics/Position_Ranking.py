"""Shared preparation and NumPy scoring for Sela's position rankings."""
import numpy as np
import pandas as pd


def rank_position(df, position, weights, score_name):
    # Support CSV headers with spaces and SQL headers with underscores.
    players = df.rename(columns=lambda c: c.strip().replace(' ', '_')).copy()
    required = ['Name', 'Club', 'Position', 'Appearances', *weights]
    missing = [c for c in required if c not in players.columns]
    if missing:
        raise ValueError('Missing required columns: ' + ', '.join(missing))
    players = players.loc[players['Position'].eq(position), required].copy()
    numeric = ['Appearances', *weights]
    for column in numeric:
        players[column] = pd.to_numeric(players[column], errors='coerce')
    players[numeric] = players[numeric].replace([np.inf, -np.inf], np.nan)
    players = players.dropna(subset=numeric)
    players = players.loc[(players['Appearances'] >= 20) &
                          (players[list(weights)] >= 0).all(axis=1)].copy()
    score = np.zeros(len(players))
    for column, weight in weights.items():
        rate = players[column].to_numpy(dtype=float) / players['Appearances'].to_numpy(dtype=float)
        players[column + '_Per_Appearance'] = rate
        # A constant metric cannot distinguish players; its contribution is zero.
        std = rate.std() if len(rate) else 0.0
        z = (rate - rate.mean()) / std if std > 0 else np.zeros(len(rate))
        players[column + '_Z'] = z
        score += weight * z
    players[score_name] = score
    # Sort full precision; equal scores retain the input order.
    order = np.argsort(-score, kind='stable')[:10]
    return players.iloc[order].reset_index(drop=True)


def run_cli(rank_function, output_name):
    import argparse
    from pathlib import Path
    import sys
    parser = argparse.ArgumentParser(description='Rank players using a weighted position score.')
    parser.add_argument('--csv', help='Use a CSV instead of SQL Server.')
    parser.add_argument('--output', default=output_name)
    args = parser.parse_args()
    if args.csv:
        try:
            df = pd.read_csv(args.csv, encoding='utf-8-sig')
        except UnicodeDecodeError:
            df = pd.read_csv(args.csv, encoding='cp1252')
    else:
        # Import SQL dependencies only when SQL is requested.
        sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
        from Pipeline.SQL_Pipeline import get_data
        df, _ = get_data()
    result = rank_function(df)
    result.to_csv(args.output, index=False, encoding='utf-8-sig')
    print(result.to_string(index=False, float_format=lambda v: f'{v:.3f}'))
    print(f'\nSaved {len(result)} players to {args.output}')
