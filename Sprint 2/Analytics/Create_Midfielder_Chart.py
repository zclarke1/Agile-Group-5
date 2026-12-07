import csv
from pathlib import Path
import matplotlib.pyplot as plt

project_folder = Path(__file__).resolve().parent.parent
csv_file = project_folder / "top_10_midfielders.csv"

with csv_file.open(encoding="utf-8-sig", newline="") as file:
    players = list(csv.DictReader(file))

names = [player["Name"] for player in players]
scores = [float(player["Midfielder_Score"]) for player in players]

fig, ax = plt.subplots(figsize=(10, 6))
ax.barh(names, scores, color="teal")
ax.invert_yaxis()
ax.set_title("Top 10 Midfielders")
ax.set_xlabel("Weighted score")

fig.tight_layout()
fig.savefig(project_folder / "top_10_midfielders_chart.png", dpi=200)
plt.close(fig)