"""
Narratives API Router - AI-generated insights
"""
from fastapi import APIRouter
from typing import Optional
from datetime import datetime

router = APIRouter()

@router.get("")
async def get_narratives(type: Optional[str] = None):
    """Get AI-generated narratives and insights"""
    from app.services.narrative_service import NarrativeGenerator
    
    try:
        generator = NarrativeGenerator()
        
        # Generate narratives (this would typically be cached/pre-generated)
        narratives = []
        
        # Hot takes
        if not type or type == 'hot_take':
            narratives.append({
                'id': '1',
                'type': 'hot_take',
                'title': 'FCS Teams Are Closing the Gap',
                'content': 'Top FCS programs are now competitive with mid-tier FBS teams, with several teams showing ratings that would place them in the top half of Group of 5 conferences.',
                'team': None,
                'date': datetime.now().strftime('%Y-%m-%d'),
                'importance': 0.85
            })
        
        # Game previews
        if not type or type == 'game_preview':
            narratives.append({
                'id': '2',
                'type': 'game_preview',
                'title': 'Top 25 Showdown This Weekend',
                'content': 'This week features several marquee matchups that could shake up the playoff picture significantly.',
                'team': None,
                'date': datetime.now().strftime('%Y-%m-%d'),
                'importance': 0.92
            })
        
        # Statistical alerts
        if not type or type == 'stat_alert':
            narratives.append({
                'id': '3',
                'type': 'stat_alert',
                'title': 'Historic Defensive Performance',
                'content': 'Several teams are on pace for historically great defensive seasons, with points allowed per game at decade lows.',
                'team': None,
                'date': datetime.now().strftime('%Y-%m-%d'),
                'importance': 0.75
            })
        
        return narratives
        
    except Exception as e:
        from fastapi import HTTPException
        raise HTTPException(status_code=500, detail=f"Error generating narratives: {str(e)}")
