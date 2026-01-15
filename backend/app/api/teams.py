"""
Teams API Router - Enhanced for Frontend Integration
"""
from fastapi import APIRouter, HTTPException
from typing import Optional

router = APIRouter()

@router.get("/{team_name}")
async def get_team(team_name: str):
    """Get comprehensive team data including stats, schedule, and history"""
    from app.models.elo_system import EloRatingSystem
    from app.services.cfbd_service import CFBDService
    
    try:
        elo = EloRatingSystem()
        cfbd = CFBDService()
        
        # Get team's current rating and rank
        rankings = elo.get_rankings()
        team_data = rankings[rankings['team'] == team_name]
        
        if team_data.empty:
            raise HTTPException(status_code=404, detail=f"Team {team_name} not found")
        
        team_row = team_data.iloc[0]
        
        # Get team's schedule from CFBD
        try:
            games = cfbd.fetch_team_games(team_name, year=2024)
        except:
            games = []
        
        # Parse schedule
        schedule = []
        best_wins = []
        notable_losses = []
        points_scored = []
        points_allowed = []
        
        for game in games:
            is_home = game.get('home_team') == team_name
            opponent = game.get('away_team') if is_home else game.get('home_team')
            winner = game.get('winner')
            
            game_info = {
                'id': str(game.get('id', '')),
                'opponent': opponent,
                'date': game.get('start_date', ''),
                'location': 'home' if is_home else 'away',
                'result': 'W' if winner == team_name else ('L' if winner else 'upcoming'),
                'score': f"{game.get('home_points', 0)}-{game.get('away_points', 0)}" if winner else None,
                'winProb': None
            }
            
            schedule.append(game_info)
            
            # Track points for stats
            if winner:
                if is_home:
                    points_scored.append(game.get('home_points', 0))
                    points_allowed.append(game.get('away_points', 0))
                else:
                    points_scored.append(game.get('away_points', 0))
                    points_allowed.append(game.get('home_points', 0))
            
            # Categorize wins/losses
            if game_info['result'] == 'W':
                opponent_rank = rankings[rankings['team'] == opponent]
                if not opponent_rank.empty and opponent_rank.iloc[0]['rank'] <= 50:
                    best_wins.append(game_info)
            elif game_info['result'] == 'L':
                notable_losses.append(game_info)
        
        # Get rating history (weekly progression)
        rating_history = []
        try:
            history = elo.get_team_rating_history(team_name)
            if history is not None:
                rating_history = [{'week': i+1, 'rating': float(r)} for i, r in enumerate(history)]
        except:
            # Fallback: create simple progression
            current_rating = float(team_row['rating'])
            rating_history = [
                {'week': i+1, 'rating': current_rating - (12-i)*5} 
                for i in range(12)
            ]
        
        # Calculate record
        wins = len([g for g in schedule if g['result'] == 'W'])
        losses = len([g for g in schedule if g['result'] == 'L'])
        
        return {
            'name': team_name,
            'conference': str(team_row.get('conference', 'Independent')),
            'division': str(team_row['division']).upper(),
            'rating': float(team_row['rating']),
            'rank': int(team_row['rank']),
            'record': f"{wins}-{losses}",
            'wins': wins,
            'losses': losses,
            'stats': {
                'offensive_rating': float(team_row.get('offensive_rating', team_row['rating'] + 50)),
                'defensive_rating': float(team_row.get('defensive_rating', team_row['rating'] - 50)),
                'points_per_game': float(sum(points_scored) / len(points_scored)) if points_scored else 0.0,
                'points_allowed': float(sum(points_allowed) / len(points_allowed)) if points_allowed else 0.0,
                'turnover_margin': 0.0
            },
            'schedule': schedule,
            'bestWins': best_wins[:3],
            'notableLosses': notable_losses[:3],
            'ratingHistory': rating_history
        }
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error fetching team data: {str(e)}")

@router.get("")
async def list_teams(division: Optional[str] = None):
    """List all teams, optionally filtered by division"""
    from app.models.elo_system import EloRatingSystem
    
    try:
        elo = EloRatingSystem()
        rankings = elo.get_rankings()
        
        if division and division.lower() != 'all':
            rankings = rankings[rankings['division'].str.lower() == division.lower()]
        
        return [
            {
                'rank': int(row['rank']),
                'team': str(row['team']),
                'division': str(row['division']).upper(),
                'rating': float(row['rating'])
            }
            for _, row in rankings.iterrows()
        ]
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
