import matplotlib.pyplot as plt
import os
import sys

# access SQL pipeline
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))

from Pipeline.SQL_Pipeline import get_data
from Analytics.Best_Goalies import top_goalies #just our results from the normalized data from our Best_Goalies.py

# get data
df, numeric_columns = get_data()

# run analytics
goalies = top_goalies(df)

# create chart
plt.figure(figsize=(10, 6))
plt.barh(goalies["Name"], goalies["Goalie_Score"])

plt.xlabel("Goalie Score")
plt.ylabel("Goalie")
plt.title("Top 10 Goalkeepers")
plt.gca().invert_yaxis()  # best goalie at top

plt.tight_layout()
plt.show()
