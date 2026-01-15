"""
Compare API Router - Head-to-head team comparisons
"""
from fastapi import APIRouter, HTTPException

router = APIRouter()

@router.get("/{team1}/{team2}")
async def compare_teams(team1: str, team2: str):
    """Compare two teams head-to-head"""
    from app.models.elo_system import EloRatingSystem
    
    try:
        elo = EloRatingSystem()
        rankings = elo.get_rankings()
        
        # Get both teams
        team1_data = rankings[rankings['team'] == team1]
        team2_data = rankings[rankings['team'] == team2]
        
        if team1_data.empty:
            raise HTTPException(status_code=404, detail=f"Team {team1} not found")
        if team2_data.empty:
            raise HTTPException(status_code=404, detail=f"Team {team2} not found")
        
        team1_row = team1_data.iloc[0]
        team2_row = team2_data.iloc[0]
        
        # Calculate win probabilities using Elo
        rating_diff = float(team1_row['rating']) - float(team2_row['rating'])
        team1_win_prob = round(1 / (1 + 10 ** (-rating_diff / 400)) * 100)
        team2_win_prob = 100 - team1_win_prob
        
        # Calculate spread (roughly 25 Elo points = 1 point spread)
        spread = round(rating_diff / 25, 1)
        
        return {
            'team1': {
                'name': team1,
                'rating': float(team1_row['rating']),
                'rank': int(team1_row['rank']),
                'stats': {
                    'offensive_rating': float(team1_row.get('offensive_rating', team1_row['rating'] + 50)),
                    'defensive_rating': float(team1_row.get('defensive_rating', team1_row['rating'] - 50)),
                    'points_per_game': 0.0,  # Would calculate from games
                    'points_allowed': 0.0
                }
            },
            'team2': {
                'name': team2,
                'rating': float(team2_row['rating']),
                'rank': int(team2_row['rank']),
                'stats': {
                    'offensive_rating': float(team2_row.get('offensive_rating', team2_row['rating'] + 50)),
                    'defensive_rating': float(team2_row.get('defensive_rating', team2_row['rating'] - 50)),
                    'points_per_game': 0.0,
                    'points_allowed': 0.0
                }
            },
            'matchup': {
                'team1WinProb': int(team1_win_prob),
                'team2WinProb': int(team2_win_prob),
                'spread': float(spread),
                'neutralSite': False
            },
            'historicalRecord': {
                'team1Wins': 0,  # Would query historical data
                'team2Wins': 0,
                'lastMeeting': None
            }
        }
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error comparing teams: {str(e)}")
