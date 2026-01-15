"""
Diagnose game data structure
"""
from app.services.cfbd_service import CFBDService

cfbd = CFBDService()

print("Fetching sample FBS games from 2025...")
games = cfbd.fetch_games(2025, 'fbs')

if games:
    print(f"\nTotal games fetched: {len(games)}")
    print("\nFirst game structure:")
    
    first_game = games[0]
    if hasattr(first_game, 'to_dict'):
        game_dict = first_game.to_dict()
    else:
        game_dict = first_game
    
    print("\nAll fields:")
    for key, value in game_dict.items():
        print(f"  {key}: {value}")
    
    print("\n" + "="*60)
    print("Checking for completed games with scores...")
    print("="*60)
    
    completed = 0
    for game in games[:10]:  # Check first 10
        gd = game.to_dict() if hasattr(game, 'to_dict') else game
        home = gd.get('home_team')
        away = gd.get('away_team')
        h_pts = gd.get('home_points')
        a_pts = gd.get('away_points')
        completed_flag = gd.get('completed')
        
        print(f"\n{home} vs {away}")
        print(f"  Home points: {h_pts}")
        print(f"  Away points: {a_pts}")
        print(f"  Completed: {completed_flag}")
        
        if h_pts is not None and a_pts is not None:
            completed += 1
    
    print(f"\nGames with scores in sample: {completed}/10")
else:
    print("No games fetched!")
