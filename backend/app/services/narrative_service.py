"""
AI Narrative Generation Service
Creates engaging, plain-English stories about teams, games, and players
Uses Anthropic's Claude API for high-quality sports journalism
"""
import anthropic
import os
import logging
from typing import Dict, List, Optional
import json
from datetime import datetime

logger = logging.getLogger(__name__)


class NarrativeGenerator:
    """
    Generates engaging sports narratives using Claude AI
    
    Content types:
    - Weekly hot takes
    - Game previews
    - Statistical rarities
    - Player spotlights
    - Upset alerts
    - Division analysis
    """
    
    def __init__(self, api_key: Optional[str] = None):
        """Initialize Anthropic API client"""
        self.api_key = api_key or os.getenv('ANTHROPIC_API_KEY')
        
        if not self.api_key:
            logger.warning("⚠️ ANTHROPIC_API_KEY not set - narrative generation disabled")
            self.client = None
        else:
            self.client = anthropic.Anthropic(api_key=self.api_key)
            logger.info("✅ Narrative Generator initialized")
        
        self.cache = {}  # Simple in-memory cache
    
    def generate(
        self,
        prompt: str,
        context: Dict,
        max_tokens: int = 1000,
        cache_key: Optional[str] = None
    ) -> str:
        """
        Generate narrative content using Claude
        
        Args:
            prompt: The generation prompt
            context: Statistical context and data
            max_tokens: Maximum response length
            cache_key: Optional cache key to avoid regenerating
        
        Returns:
            Generated narrative text
        """
        if not self.client:
            return "Narrative generation not available (API key not set)"
        
        # Check cache
        if cache_key and cache_key in self.cache:
            logger.info(f"📦 Using cached narrative: {cache_key}")
            return self.cache[cache_key]
        
        try:
            # Build full prompt with context
            full_prompt = self._build_prompt(prompt, context)
            
            # Call Claude API
            response = self.client.messages.create(
                model="claude-sonnet-4-20250514",
                max_tokens=max_tokens,
                messages=[
                    {
                        "role": "user",
                        "content": full_prompt
                    }
                ]
            )
            
            # Extract text
            narrative = response.content[0].text
            
            # Cache if key provided
            if cache_key:
                self.cache[cache_key] = narrative
            
            logger.info(f"✅ Generated narrative ({len(narrative)} chars)")
            
            return narrative
            
        except Exception as e:
            logger.error(f"❌ Error generating narrative: {e}")
            return f"Unable to generate narrative: {str(e)}"
    
    def _build_prompt(self, base_prompt: str, context: Dict) -> str:
        """Build comprehensive prompt with context and style guidelines"""
        
        style_guide = """
Style Guidelines:
- Write in an engaging, conversational tone like FiveThirtyEight or The Athletic
- Use plain English - avoid jargon unless explaining it
- Ground every claim in specific statistics from the context
- Be analytical but accessible to casual fans
- Show enthusiasm but avoid hyperbole
- Use concrete examples and comparisons
- Keep paragraphs short (2-4 sentences)
- Avoid generic AI phrases like "delve", "it's worth noting", "in conclusion"
- Never use clichés like "David vs Goliath"
- Always provide context for statistics (e.g., "This ranks #3 nationally")

Tone: Excited but analytical. Think smart friend explaining why a game matters.
"""
        
        context_str = json.dumps(context, indent=2)
        
        full_prompt = f"""{base_prompt}

{style_guide}

Statistical Context:
{context_str}

Write a compelling 2-3 paragraph narrative based on this data. Make it engaging for casual fans while maintaining analytical rigor."""
        
        return full_prompt
    
    def generate_weekly_hot_take(
        self,
        team_data: Dict,
        insight_type: str = "defensive_streak"
    ) -> str:
        """Generate a weekly "hot take" about an interesting team story"""
        
        prompts = {
            "defensive_streak": """
                Write a hot take about this team's impressive defensive performance.
                Focus on what makes it special and put it in historical context.
                Include: pressure rates, points allowed, national rankings.
            """,
            "offensive_explosion": """
                Write about this team's explosive offensive performance.
                Highlight the efficiency, big plays, and what's driving success.
            """,
            "upset_brewing": """
                Write an "upset alert" for this matchup.
                Explain why the underdog has a real chance despite the odds.
            """
        }
        
        prompt = prompts.get(insight_type, prompts["defensive_streak"])
        
        return self.generate(
            prompt=prompt,
            context=team_data,
            cache_key=f"hot_take_{team_data.get('team')}_{insight_type}"
        )
    
    def generate_game_preview(
        self,
        game_data: Dict,
        prediction: Dict,
        team_stats: Dict
    ) -> str:
        """Generate an engaging game preview with storylines"""
        
        prompt = f"""
Write a compelling game preview for this matchup:

Home Team: {game_data['home_team']}
Away Team: {game_data['away_team']}
Prediction: {prediction['home_team']} {prediction['home_win_prob']}% | {prediction['away_team']} {prediction['away_win_prob']}%

Structure:
1. Opening Hook (1 sentence): Why this game matters
2. The Storyline (2-3 sentences): Key narrative angles
3. The X-Factor (2 sentences): What will decide the game
4. Prediction (1-2 sentences): Your take on the outcome

Make it exciting but analytical. Ground everything in the stats provided.
"""
        
        context = {
            "game": game_data,
            "prediction": prediction,
            "stats": team_stats
        }
        
        return self.generate(
            prompt=prompt,
            context=context,
            cache_key=f"preview_{game_data.get('game_id')}"
        )
    
    def generate_statistical_rarity(
        self,
        stat_data: Dict,
        rarity_type: str = "first_time_since"
    ) -> str:
        """Generate narrative about a statistically rare occurrence"""
        
        prompt = """
Write about this statistically rare occurrence in college football.
Make the reader appreciate why it's special and what it means.
Use phrases like "Only X teams have done this" or "First time since YEAR".
Keep it punchy and surprising.
"""
        
        return self.generate(
            prompt=prompt,
            context=stat_data,
            max_tokens=600,
            cache_key=f"rarity_{rarity_type}_{stat_data.get('team')}"
        )
    
    def generate_player_spotlight(
        self,
        player_data: Dict,
        context_data: Dict
    ) -> str:
        """Generate a player spotlight narrative"""
        
        prompt = f"""
Write a player spotlight for:

Player: {player_data.get('name')}
Position: {player_data.get('position')}
Team: {player_data.get('team')}
Division: {player_data.get('division')}

Highlight:
- Recent performance stats
- What makes them special
- Cross-division context (how would they compare in FBS?)
- Why people should be watching them

Keep it enthusiastic but grounded in numbers.
"""
        
        context = {
            "player": player_data,
            "context": context_data
        }
        
        return self.generate(
            prompt=prompt,
            context=context,
            max_tokens=800,
            cache_key=f"player_{player_data.get('name')}"
        )
    
    def generate_cross_division_insight(
        self,
        analysis_data: Dict,
        insight_focus: str = "gap_shrinking"
    ) -> str:
        """Generate insights about cross-division dynamics"""
        
        prompts = {
            "gap_shrinking": """
                Write about how the gap between FBS and FCS (or other divisions) 
                is changing over time. Use historical win rates, recruiting data,
                and specific examples to tell the story.
            """,
            "top_fcs_vs_fbs": """
                Analyze how the top FCS teams would fare in FBS conferences.
                Use concrete comparisons and predictive modeling.
            """,
            "lower_division_talent": """
                Highlight impressive performances from D2/D3 players that
                would be notable even in higher divisions.
            """
        }
        
        prompt = prompts.get(insight_focus, prompts["gap_shrinking"])
        
        return self.generate(
            prompt=prompt,
            context=analysis_data,
            max_tokens=1200,
            cache_key=f"cross_div_{insight_focus}"
        )
    
    def generate_upset_alert(
        self,
        game_data: Dict,
        reasons: List[str]
    ) -> str:
        """Generate an upset alert with reasoning"""
        
        prompt = f"""
Write an "Upset Alert" for this game:

Matchup: {game_data.get('away_team')} @ {game_data.get('home_team')}
Spread: {game_data.get('spread')}
Model Prediction: {game_data.get('prediction')}

Why it could be close:
{chr(10).join('- ' + r for r in reasons)}

Structure:
1. Bold claim (Why this could be close)
2. Supporting evidence (2-3 data points)
3. Counterpoint (Why favorite still likely wins)
4. Bottom line (Specific probability assessment)

Make it punchy and data-driven.
"""
        
        context = {
            "game": game_data,
            "upset_factors": reasons
        }
        
        return self.generate(
            prompt=prompt,
            context=context,
            max_tokens=600,
            cache_key=f"upset_{game_data.get('game_id')}"
        )
    
    def batch_generate(
        self,
        generation_tasks: List[Dict]
    ) -> List[Dict]:
        """
        Generate multiple narratives efficiently
        
        Args:
            generation_tasks: List of dicts with 'type', 'data', 'context'
        
        Returns:
            List of results with generated narratives
        """
        results = []
        
        for task in generation_tasks:
            task_type = task.get('type')
            data = task.get('data', {})
            context = task.get('context', {})
            
            try:
                if task_type == 'hot_take':
                    narrative = self.generate_weekly_hot_take(data, context.get('insight_type'))
                elif task_type == 'game_preview':
                    narrative = self.generate_game_preview(
                        data, 
                        context.get('prediction', {}),
                        context.get('team_stats', {})
                    )
                elif task_type == 'player_spotlight':
                    narrative = self.generate_player_spotlight(data, context)
                elif task_type == 'upset_alert':
                    narrative = self.generate_upset_alert(data, context.get('reasons', []))
                else:
                    narrative = f"Unknown task type: {task_type}"
                
                results.append({
                    'task_type': task_type,
                    'narrative': narrative,
                    'success': True
                })
                
            except Exception as e:
                logger.error(f"❌ Error in batch task {task_type}: {e}")
                results.append({
                    'task_type': task_type,
                    'narrative': f"Error: {str(e)}",
                    'success': False
                })
        
        return results
    
    def clear_cache(self):
        """Clear narrative cache (call weekly to refresh content)"""
        self.cache = {}
        logger.info("🗑️ Narrative cache cleared")


# Example usage
if __name__ == "__main__":
    print("📝 Testing Narrative Generator")
    
    # Note: Requires ANTHROPIC_API_KEY in environment
    generator = NarrativeGenerator()
    
    if generator.client:
        # Example: Generate hot take
        team_data = {
            "team": "Montana",
            "division": "FCS",
            "defensive_metrics": {
                "pressure_rate": 0.47,
                "points_allowed_last_3": [14, 10, 13],
                "national_rank": 5
            },
            "streak": "3 straight games under 14 points",
            "context": "Only 8 FCS teams have accomplished this feat this season"
        }
        
        print("\n🔥 Generating Hot Take...")
        hot_take = generator.generate_weekly_hot_take(team_data, "defensive_streak")
        print("\n" + hot_take)
    else:
        print("\n⚠️ API key not set - skipping generation test")
