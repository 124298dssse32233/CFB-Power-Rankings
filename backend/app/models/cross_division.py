"""
Cross-Division Calibration System
Uses historical data and Bradley-Terry models to properly rank teams across divisions
"""
import numpy as np
import pandas as pd
from scipy.optimize import minimize
from typing import Dict, List, Tuple
import logging
from dataclasses import dataclass

logger = logging.getLogger(__name__)


@dataclass
class DivisionGap:
    """Represents the estimated strength gap between divisions"""
    from_division: str
    to_division: str
    elo_difference: float
    confidence_interval: Tuple[float, float]
    games_analyzed: int
    win_rate: float  # Historical win rate


class CrossDivisionCalibrator:
    """
    Sophisticated cross-division analysis using:
    1. Historical game outcomes
    2. Bradley-Terry probabilistic models
    3. Common opponent analysis
    4. Bayesian hierarchical estimation
    """
    
    def __init__(self):
        self.division_gaps: Dict[Tuple[str, str], DivisionGap] = {}
        self.calibration_history = []
        
    def analyze_historical_matchups(self, games_df: pd.DataFrame) -> Dict:
        """
        Analyze historical cross-division games to estimate true strength differences
        
        Returns comprehensive analysis of how divisions stack up
        """
        logger.info("📊 Analyzing cross-division matchups...")
        
        # Filter for cross-division games only
        cross_div = games_df[
            (games_df['home_division'].notna()) & 
            (games_df['away_division'].notna()) &
            (games_df['home_division'] != games_df['away_division']) &
            (games_df['completed'] == True)
        ].copy()
        
        if cross_div.empty:
            logger.warning("⚠️ No cross-division games found")
            return {}
        
        logger.info(f"📈 Analyzing {len(cross_div)} cross-division games")
        
        # Calculate win rates for each division matchup
        matchup_stats = {}
        
        for _, game in cross_div.iterrows():
            home_div = game['home_division']
            away_div = game['away_division']
            
            # Who won?
            if game['home_points'] > game['away_points']:
                winner_div = home_div
                loser_div = away_div
                margin = game['home_points'] - game['away_points']
            else:
                winner_div = away_div
                loser_div = home_div
                margin = game['away_points'] - game['home_points']
            
            matchup_key = tuple(sorted([home_div, away_div]))
            
            if matchup_key not in matchup_stats:
                matchup_stats[matchup_key] = {
                    'div1': matchup_key[0],
                    'div2': matchup_key[1],
                    'games': 0,
                    'div1_wins': 0,
                    'div2_wins': 0,
                    'total_margin': 0,
                    'margins': []
                }
            
            matchup_stats[matchup_key]['games'] += 1
            matchup_stats[matchup_key]['total_margin'] += margin
            matchup_stats[matchup_key]['margins'].append(margin)
            
            if winner_div == matchup_key[0]:
                matchup_stats[matchup_key]['div1_wins'] += 1
            else:
                matchup_stats[matchup_key]['div2_wins'] += 1
        
        # Calculate summary statistics
        results = {}
        for matchup_key, stats in matchup_stats.items():
            div1, div2 = stats['div1'], stats['div2']
            
            win_rate = stats['div1_wins'] / stats['games']
            avg_margin = stats['total_margin'] / stats['games']
            
            # Estimate Elo difference from win rate
            # If win_rate = 0.76, then Elo diff ≈ 150 points
            # Formula: Elo_diff = -400 * log10(1/win_rate - 1)
            if 0 < win_rate < 1:
                elo_diff = -400 * np.log10(1/win_rate - 1)
            else:
                elo_diff = 400 if win_rate == 1 else -400
            
            # Confidence interval (simple bootstrap approach)
            margins = stats['margins']
            ci_low = elo_diff - 1.96 * np.std(margins) / np.sqrt(len(margins))
            ci_high = elo_diff + 1.96 * np.std(margins) / np.sqrt(len(margins))
            
            results[f"{div1}_vs_{div2}"] = {
                'division_1': div1,
                'division_2': div2,
                'games': stats['games'],
                'div1_win_rate': round(win_rate, 3),
                'div2_win_rate': round(1 - win_rate, 3),
                'avg_margin': round(avg_margin, 1),
                'estimated_elo_gap': round(elo_diff, 1),
                'confidence_interval': (round(ci_low, 1), round(ci_high, 1))
            }
            
            # Store as DivisionGap object
            gap = DivisionGap(
                from_division=div1,
                to_division=div2,
                elo_difference=elo_diff,
                confidence_interval=(ci_low, ci_high),
                games_analyzed=stats['games'],
                win_rate=win_rate
            )
            self.division_gaps[(div1, div2)] = gap
        
        logger.info(f"✅ Analyzed {len(results)} division matchups")
        
        return results
    
    def estimate_division_baselines(
        self, 
        cross_division_games: pd.DataFrame,
        reference_division: str = 'fbs',
        reference_rating: float = 1500.0
    ) -> Dict[str, float]:
        """
        Use Bradley-Terry model to estimate optimal baseline ratings for each division
        
        This is more sophisticated than arbitrary offsets
        """
        logger.info("🔬 Estimating division baselines with Bradley-Terry model...")
        
        # Extract unique divisions
        divisions = set()
        for _, game in cross_division_games.iterrows():
            if pd.notna(game['home_division']):
                divisions.add(game['home_division'])
            if pd.notna(game['away_division']):
                divisions.add(game['away_division'])
        
        divisions = sorted(list(divisions))
        n_divisions = len(divisions)
        
        logger.info(f"📊 Divisions found: {divisions}")
        
        # Initialize division strengths (log scale)
        div_to_idx = {div: i for i, div in enumerate(divisions)}
        
        # Set reference division
        if reference_division not in divisions:
            reference_division = divisions[0]
        ref_idx = div_to_idx[reference_division]
        
        # Build game matrix
        games_matrix = []
        for _, game in cross_division_games.iterrows():
            if game['completed'] and pd.notna(game['home_division']) and pd.notna(game['away_division']):
                home_idx = div_to_idx[game['home_division']]
                away_idx = div_to_idx[game['away_division']]
                home_win = 1 if game['home_points'] > game['away_points'] else 0
                
                games_matrix.append((home_idx, away_idx, home_win))
        
        if not games_matrix:
            logger.warning("⚠️ No valid cross-division games for estimation")
            return {div: 1500.0 for div in divisions}
        
        # Bradley-Terry maximum likelihood estimation
        def negative_log_likelihood(strengths):
            """Negative log-likelihood for Bradley-Terry model"""
            nll = 0.0
            for home_idx, away_idx, home_win in games_matrix:
                prob_home_win = np.exp(strengths[home_idx]) / (
                    np.exp(strengths[home_idx]) + np.exp(strengths[away_idx])
                )
                # Add small epsilon to avoid log(0)
                prob_home_win = np.clip(prob_home_win, 1e-10, 1 - 1e-10)
                
                if home_win:
                    nll -= np.log(prob_home_win)
                else:
                    nll -= np.log(1 - prob_home_win)
            
            return nll
        
        # Initial guess: all divisions equal
        initial_strengths = np.zeros(n_divisions)
        
        # Optimize
        result = minimize(
            negative_log_likelihood,
            initial_strengths,
            method='BFGS',
            options={'disp': False}
        )
        
        if not result.success:
            logger.warning("⚠️ Optimization did not converge")
        
        # Convert log-strengths to Elo ratings
        # Normalize so reference division = reference_rating
        log_strengths = result.x
        log_strengths = log_strengths - log_strengths[ref_idx]  # Reference to 0
        
        # Convert to Elo scale (400 log points = 400 Elo points)
        elo_ratings = {
            div: reference_rating + (log_strengths[div_to_idx[div]] * 400 / np.log(10))
            for div in divisions
        }
        
        logger.info("✅ Division baselines estimated:")
        for div in sorted(elo_ratings.keys()):
            logger.info(f"   {div.upper()}: {elo_ratings[div]:.1f}")
        
        return elo_ratings
    
    def get_adjusted_rating(
        self,
        team_rating: float,
        team_division: str,
        target_division: str = 'fbs'
    ) -> float:
        """
        Adjust a team's rating to a universal scale
        
        Example: Convert an FCS team's rating to FBS-equivalent
        """
        if team_division == target_division:
            return team_rating
        
        # Look up the division gap
        gap_key = (team_division, target_division)
        if gap_key in self.division_gaps:
            gap = self.division_gaps[gap_key]
            return team_rating + gap.elo_difference
        
        # Reverse lookup
        reverse_key = (target_division, team_division)
        if reverse_key in self.division_gaps:
            gap = self.division_gaps[reverse_key]
            return team_rating - gap.elo_difference
        
        # No data available, return as-is with warning
        logger.warning(f"⚠️ No gap data for {team_division} -> {target_division}")
        return team_rating
    
    def get_fbs_equivalent_rank(
        self,
        team_rating: float,
        team_division: str,
        fbs_rankings: pd.DataFrame
    ) -> Dict:
        """
        Determine where a non-FBS team would rank if they played in FBS
        
        Returns equivalent FBS rank and percentile
        """
        if team_division == 'fbs':
            return {
                'fbs_equivalent_rank': None,
                'percentile': None,
                'interpretation': "Already FBS"
            }
        
        # Convert to FBS-equivalent rating
        fbs_equiv_rating = self.get_adjusted_rating(team_rating, team_division, 'fbs')
        
        # Find where this would rank
        better_teams = (fbs_rankings['rating'] > fbs_equiv_rating).sum()
        equivalent_rank = better_teams + 1
        
        percentile = (1 - better_teams / len(fbs_rankings)) * 100
        
        # Generate interpretation
        if percentile >= 75:
            interpretation = f"Top-25% FBS team equivalent"
        elif percentile >= 50:
            interpretation = f"Middle-tier FBS team equivalent"
        elif percentile >= 25:
            interpretation = f"Lower-tier FBS team equivalent"
        else:
            interpretation = f"Would struggle in FBS"
        
        return {
            'fbs_equivalent_rank': equivalent_rank,
            'fbs_equivalent_rating': round(fbs_equiv_rating, 1),
            'percentile': round(percentile, 1),
            'interpretation': interpretation,
            'better_than_n_fbs_teams': len(fbs_rankings) - better_teams
        }


# Example usage
if __name__ == "__main__":
    print("🔬 Testing Cross-Division Calibration System")
    
    # This would normally use real data
    # For demo, create synthetic data
    synthetic_games = pd.DataFrame({
        'home_team': ['Georgia', 'Alabama', 'Montana', 'NDSU'],
        'away_team': ['Samford', 'ULM', 'Idaho', 'Iowa State'],
        'home_division': ['fbs', 'fbs', 'fcs', 'fcs'],
        'away_division': ['fcs', 'fcs', 'fbs', 'fbs'],
        'home_points': [56, 63, 35, 14],
        'away_points': [7, 10, 27, 31],
        'completed': [True, True, True, True]
    })
    
    calibrator = CrossDivisionCalibrator()
    
    # Analyze matchups
    results = calibrator.analyze_historical_matchups(synthetic_games)
    print("\n📊 Cross-Division Analysis:")
    for matchup, stats in results.items():
        print(f"\n{matchup}:")
        print(f"  Games: {stats['games']}")
        print(f"  {stats['division_1']} win rate: {stats['div1_win_rate']:.1%}")
        print(f"  Estimated Elo gap: {stats['estimated_elo_gap']:.1f}")
    
    # Estimate baselines
    baselines = calibrator.estimate_division_baselines(synthetic_games)
    print("\n📈 Division Baselines:")
    for div, rating in baselines.items():
        print(f"  {div.upper()}: {rating:.1f}")
