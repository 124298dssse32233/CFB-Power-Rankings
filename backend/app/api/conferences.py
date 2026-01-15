"""
Conferences API Router
"""
from fastapi import APIRouter, HTTPException
from typing import Optional

router = APIRouter()

@router.get("/{conference_name}")
async def get_conference(conference_name: str):
    """Get conference standings and analysis"""
    from app.models.elo_system import EloRatingSystem
    
    try:
        elo = EloRatingSystem()
        rankings = elo.get_rankings()
        
        # Filter teams by conference
        conf_teams = rankings[rankings['conference'] == conference_name]
        
        if conf_teams.empty:
            raise HTTPException(status_code=404, detail=f"Conference {conference_name} not found")
        
        # Create standings
        standings = []
        for idx, row in conf_teams.iterrows():
            standings.append({
                'rank': int(row['rank']),
                'team': str(row['team']),
                'conferenceRecord': '0-0',  # Would need game data
                'overallRecord': '0-0',     # Would need game data
                'rating': float(row['rating']),
                'trend': 0  # Would calculate from history
            })
        
        # Calculate conference metrics
        avg_rating = float(conf_teams['rating'].mean())
        top_team = str(conf_teams.iloc[0]['team'])
        division = str(conf_teams.iloc[0]['division']).upper()
        
        # Generate trend data (simplified)
        trends = [
            {'week': i+1, 'avgRating': avg_rating - (12-i)*3}
            for i in range(12)
        ]
        
        # Key matchups (would need schedule data)
        key_matchups = []
        teams_list = conf_teams['team'].tolist()
        if len(teams_list) >= 2:
            key_matchups.append({
                'team1': teams_list[0],
                'team2': teams_list[1],
                'date': 'TBD',
                'importance': 0.85
            })
        
        return {
            'name': conference_name,
            'division': division,
            'standings': standings,
            'avgRating': avg_rating,
            'topTeam': top_team,
            'keyMatchups': key_matchups,
            'trends': trends
        }
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error fetching conference data: {str(e)}")

@router.get("")
async def list_conferences():
    """List all conferences"""
    from app.models.elo_system import EloRatingSystem
    
    try:
        elo = EloRatingSystem()
        rankings = elo.get_rankings()
        
        conferences = rankings['conference'].unique().tolist()
        
        return [
            {'name': conf, 'teams': int((rankings['conference'] == conf).sum())}
            for conf in conferences
        ]
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
