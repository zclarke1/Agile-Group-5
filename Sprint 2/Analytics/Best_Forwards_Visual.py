import matplotlib.pyplot as plt
import os
import sys

# access SQL pipeline
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))

from Pipeline.SQL_Pipeline import get_data
from Analytics.Best_Forwards import top_forwards

# get data
df, numeric_columns = get_data()

# run analytics
forwards = top_forwards(df)

# create chart
plt.figure(figsize=(10, 6))
plt.barh(forwards["Name"], forwards["Forward_Score"])

plt.xlabel("Forward Score")
plt.ylabel("Forward")
plt.title("Top 10 Forwards")
plt.gca().invert_yaxis()  # best forwards at top

plt.tight_layout()
plt.show()
