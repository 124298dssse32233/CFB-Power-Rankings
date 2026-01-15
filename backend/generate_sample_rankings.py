"""
Generate Sample Elo Ratings for Demo
"""
from app.models.elo_system import EloRatingSystem
import random

print("=" * 60)
print("Generating Sample Rankings for Demo")
print("=" * 60)

elo = EloRatingSystem()

# Top FBS teams with realistic ratings
fbs_teams = [
    "Georgia", "Michigan", "Ohio State", "Alabama", "Texas",
    "Oregon", "Penn State", "Notre Dame", "Florida State", "Washington",
    "LSU", "USC", "Tennessee", "Oklahoma", "Clemson",
    "Utah", "Kansas State", "Tulane", "Ole Miss", "UCLA"
]

# Top FCS teams
fcs_teams = [
    "South Dakota State", "Montana", "North Dakota State", "Sacramento State",
    "Incarnate Word", "William & Mary", "Idaho", "Montana State"
]

# D2 teams
d2_teams = ["Grand Valley State", "Ferris State", "Colorado Mines", "Pittsburg State"]

# D3 teams
d3_teams = ["Mount Union", "Mary Hardin-Baylor", "North Central", "UW-Whitewater"]

# Simulate some games to generate realistic ratings
print("\nSimulating season games...")

# FBS inter-conference games
for i in range(len(fbs_teams)):
    for j in range(i+1, min(i+8, len(fbs_teams))):
        # Simulate game (higher ranked team wins 70% of time)
        if random.random() < 0.7:
            winner_score = random.randint(24, 45)
            loser_score = random.randint(10, 23)
            elo.process_game(fbs_teams[i], fbs_teams[j], winner_score, loser_score, False)
        else:
            winner_score = random.randint(24, 45)
            loser_score = random.randint(10, 23)
            elo.process_game(fbs_teams[j], fbs_teams[i], winner_score, loser_score, False)

# FCS games
for i in range(len(fcs_teams)-1):
    winner_score = random.randint(28, 42)
    loser_score = random.randint(14, 27)
    elo.process_game(fcs_teams[i], fcs_teams[i+1], winner_score, loser_score, False)

# D2 games
for i in range(len(d2_teams)-1):
    winner_score = random.randint(21, 35)
    loser_score = random.randint(10, 20)
    elo.process_game(d2_teams[i], d2_teams[i+1], winner_score, loser_score, False)

# D3 games
for i in range(len(d3_teams)-1):
    winner_score = random.randint(24, 38)
    loser_score = random.randint(14, 23)
    elo.process_game(d3_teams[i], d3_teams[i+1], winner_score, loser_score, False)

rankings = elo.get_rankings()

print(f"\n{'=' * 60}")
print(f"✓ Generated {len(rankings)} team rankings")
print(f"{'=' * 60}")
print("\nTop 25:")
for _, team in rankings.head(25).iterrows():
    fbs_equiv = ""
    if team['division'] != 'FBS':
        fbs_equiv = f" (FBS equiv: #{team['rank']})"
    print(f"  #{team['rank']:3d}  {team['team']:30s}  {team['division']:5s}  {int(team['rating'])}{fbs_equiv}")

print(f"\n{'=' * 60}")
print("✓ Backend ready with sample data!")
print(f"{'=' * 60}")
