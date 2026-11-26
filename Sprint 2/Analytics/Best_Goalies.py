#imports
import numpy as np

#We'll use 3 quantifiers that measure goalie performance goals_saved = Goals saved / Appearances, 
#clean_game = Clean sheets / Appearances and goals_conceded = Goals conceded / Appearances. Each category have a different impact
#E.g., goals_saved and clean_game make a positive impact while goals conceded makes a negetive impact
#ratios (0.5)goals_saved + (0.3)clean_game - (0.2)goals_conceded Decided to make goals_saved have the largest impact because that involves individual performance
#however we should normalize each measure since e.g., a goalie with a terrible defence will have a lot more saved shots than a goalie with a great
#defence, just because he saved more goals it doesn't make him 5x better than the team with a great defence
def top_goalies(df):
    players = df.dropna(subset=["Saves","Goals_conceded","Clean_sheets","Appearances"])
    #minimum 20 appearances to eliminate bias
    players = players[players["Appearances"] >= 20].copy()
    games = players["Appearances"].to_numpy(dtype=float)
    #ratios
    goals_saved = players["Saves"].to_numpy(dtype=float) / games
    clean_game = players["Clean_sheets"].to_numpy(dtype=float) / games
    goals_conceded = players["Goals_conceded"].to_numpy(dtype=float) / games
    players["Goals_Saved_Per_Appearance"] = np.round(goals_saved, 3)
    players["Clean_Sheets_Per_Appearance"] = np.round(clean_game, 3)
    players["Goals_Conceded_Per_Appearance"] = np.round(goals_conceded, 3)

    #normalize each ratio
    saved_norm = (goals_saved - goals_saved.mean()) / goals_saved.std()
    clean_norm = (clean_game - clean_game.mean()) / clean_game.std()
    conceded_norm = (goals_conceded - goals_conceded.mean()) / goals_conceded.std()
    #weighted goalie score
    players["Goalie_Score"] = np.round((0.5 * saved_norm) + (0.3 * clean_norm) - (0.2 * conceded_norm), 3) #round to 3 decimal places
    order = np.argsort(-players["Goalie_Score"].to_numpy(),kind="stable")[:10]

    return players.iloc[order][["Name","Club","Position","Appearances", "Saves","Clean_sheets","Goals_conceded","Goalie_Score"]]


#this part only runs when the file is run directly
if __name__ == "__main__":
    import os
    import sys
    #get path for sql pipeline
    sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
    from Pipeline.SQL_Pipeline import get_data

    df, numeric_columns = get_data()

    result = top_goalies(df)

    result.to_csv("top_10_goalies.csv", index=False)

    print(result.to_string(index=False))