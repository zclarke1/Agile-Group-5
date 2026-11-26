#imports
import numpy as np

#We'll use 3 quantifiers that measure forward performance goals_per_game = Goals / Appearances,
#shooting_accuracy = Shots_on_target / Shots and offsides_per_game = Offsides / Appearances. Each category have a different impact
#E.g., goals_per_game and shooting_accuracy make a positive impact while offsides_per_game makes a negetive impact
#ratios (0.6)goals_per_game + (0.3)shooting_accuracy - (0.1)offsides_per_game Decided to make goals_per_game have the largest impact because scoring goals
#is the primary responsibility of a forward
#however we should normalize each measure since e.g., players who attempt a lot more shots may have different shooting accuracies than players with fewer shots
#normalizing each ratio ensures no single statistic dominates the rankings because of the amount of opportunities they've had
def top_forwards(df):
    players = df.dropna(subset=["Goals","Shots_on_target","Shots","Offsides","Appearances"])
    #minimum 20 appearances to eliminate bias
    players = players[players["Appearances"] >= 20].copy()
    games = players["Appearances"].to_numpy(dtype=float)
    #ratios
    goals_per_game = players["Goals"].to_numpy(dtype=float) / games
    shooting_accuracy = players["Shots_on_target"].to_numpy(dtype=float) / players["Shots"].to_numpy(dtype=float)
    offsides_per_game = players["Offsides"].to_numpy(dtype=float) / games
    players["Goals_Per_Appearance"] = np.round(goals_per_game, 3)
    players["Shooting_Accuracy"] = np.round(shooting_accuracy, 3)
    players["Offsides_Per_Appearance"] = np.round(offsides_per_game, 3)

    #normalize each ratio
    goals_norm = (goals_per_game - goals_per_game.mean()) / goals_per_game.std()
    accuracy_norm = (shooting_accuracy - shooting_accuracy.mean()) / shooting_accuracy.std()
    offsides_norm = (offsides_per_game - offsides_per_game.mean()) / offsides_per_game.std()
    #weighted forward score
    players["Forward_Score"] = np.round((0.6 * goals_norm) + (0.3 * accuracy_norm) - (0.1 * offsides_norm), 3) #round to 3 decimal places
    order = np.argsort(-players["Forward_Score"].to_numpy(),kind="stable")[:10]

    return players.iloc[order][["Name","Club","Position","Appearances","Goals","Shots","Shots_on_target","Offsides","Forward_Score"]]


#this part only runs when the file is run directly
if __name__ == "__main__":
    import os
    import sys
    #get path for sql pipeline
    sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
    from Pipeline.SQL_Pipeline import get_data

    df, numeric_columns = get_data()

    result = top_forwards(df)

    result.to_csv("top_10_forwards.csv", index=False)

    print(result.to_string(index=False))