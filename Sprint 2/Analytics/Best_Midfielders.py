"""Rank midfielders by creation, defending and scoring per appearance."""
try:
    from .Position_Ranking import rank_position, run_cli
except ImportError:
    from Position_Ranking import rank_position, run_cli

# Proposed project weights, to review with the team (not an objective skill measure).
WEIGHTS = {'Assists': 0.35, 'Big_chances_created': 0.30,
           'Tackles': 0.20, 'Goals': 0.15}


def top_midfielders(df):
    return rank_position(df, 'Midfielder', WEIGHTS, 'Midfielder_Score')


if __name__ == '__main__':
    run_cli(top_midfielders, 'top_10_midfielders.csv')
