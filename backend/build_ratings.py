"""
Process fetched games and build Elo ratings
"""
from app.models.elo_system import EloRatingSystem
from app.services.cfbd_service import CFBDService
import pandas as pd

print("=" * 60)
print("Building Elo Ratings from Fetched Games")
print("=" * 60)

# Initialize services
cfbd = CFBDService()
elo = EloRatingSystem()

# Fetch 2024 games
print("\nFetching games...")
games_data = []

for division in ['fbs', 'fcs', 'ii', 'iii']:
    games = cfbd.fetch_games(2024, division)
    for game in games:
        # Convert to dict if needed
        if hasattr(game, 'to_dict'):
            game_dict = game.to_dict()
        else:
            game_dict = game
        
        # Only process completed games
        if game_dict.get('home_points') is not None and game_dict.get('away_points') is not None:
            games_data.append({
                'home_team': game_dict.get('home_team'),
                'away_team': game_dict.get('away_team'),
                'home_points': game_dict.get('home_points'),
                'away_points': game_dict.get('away_points'),
                'completed': True,
                'neutral_site': game_dict.get('neutral_site', False)
            })

print(f"\nCompleted games to process: {len(games_data)}")

# Convert to DataFrame
games_df = pd.DataFrame(games_data)

# Process through Elo system
print("\nProcessing games through Elo system...")
for _, game in games_df.iterrows():
    home = game['home_team']
    away = game['away_team']
    home_score = game['home_points']
    away_score = game['away_points']
    neutral = game.get('neutral_site', False)
    
    elo.process_game(home, away, home_score, away_score, neutral)

# Get rankings
print("\nGenerating rankings...")
rankings = elo.get_rankings()

print(f"\n{'=' * 60}")
print(f"✓ Elo Ratings Built Successfully!")
print(f"{'=' * 60}")
print(f"Total teams ranked: {len(rankings)}")
print(f"\nTop 10 Teams:")
print(rankings.head(10)[['rank', 'team', 'division', 'rating']].to_string(index=False))

print(f"\n{'=' * 60}")
print("✓ Backend ready to serve rankings!")
print(f"{'=' * 60}")
