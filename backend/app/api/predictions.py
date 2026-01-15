"""
Predictions API Router - Enhanced for Frontend
"""
from fastapi import APIRouter, Query
from typing import Optional

router = APIRouter()

@router.get("")
async def get_predictions(week: Optional[int] = None):
    """Get game predictions for upcoming games"""
    from app.models.elo_system import EloRatingSystem
    from app.services.cfbd_service import CFBDService
    from datetime import datetime
    
    try:
        elo = EloRatingSystem()
        cfbd = CFBDService()
        
        # Get upcoming games
        try:
            games = cfbd.fetch_week_games(2024, week=week)
        except:
            games = []
        
        predictions = []
        for game in games:
            home_team = game.get('home_team')
            away_team = game.get('away_team')
            
            # Skip if game already completed
            if game.get('completed'):
                continue
            
            # Get prediction
            try:
                pred = elo.predict_game(home_team, away_team, neutral=game.get('neutral_site', False))
                
                home_prob = int(pred.get('home_win_prob', 50))
                away_prob = 100 - home_prob
                
                # Determine confidence based on probability gap
                prob_diff = abs(home_prob - 50)
                if prob_diff > 30:
                    confidence = 'high'
                elif prob_diff > 15:
                    confidence = 'medium'
                else:
                    confidence = 'low'
                
                # Upset potential if close game with ranked team
                upset_potential = (prob_diff < 15 and (home_prob > 40 and home_prob < 60))
                
                predictions.append({
                    'id': str(game.get('id', '')),
                    'homeTeam': home_team,
                    'awayTeam': away_team,
                    'homeWinProb': home_prob,
                    'awayWinProb': away_prob,
                    'spread': round(pred.get('spread', 0), 1),
                    'date': game.get('start_date', ''),
                    'venue': game.get('venue', 'TBD'),
                    'confidence': confidence,
                    'upsetPotential': upset_potential
                })
            except:
                continue
        
        return predictions
        
    except Exception as e:
        from fastapi import HTTPException
        raise HTTPException(status_code=500, detail=f"Error fetching predictions: {str(e)}")
