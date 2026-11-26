"""Rank defenders by defensive actions and errors per appearance."""
try:
    from .Position_Ranking import rank_position, run_cli
except ImportError:
    from Position_Ranking import rank_position, run_cli

# Errors reduce the score. Absolute weights total 1.0.
# Proposed project weights, to review with the team.
WEIGHTS = {'Tackles': 0.30, 'Interceptions': 0.30,
           'Clearances': 0.25, 'Errors_leading_to_goal': -0.15}


def top_defenders(df):
    return rank_position(df, 'Defender', WEIGHTS, 'Defender_Score')


if __name__ == '__main__':
    run_cli(top_defenders, 'top_10_defenders.csv')
