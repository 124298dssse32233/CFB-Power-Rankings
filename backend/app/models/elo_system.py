"""
Advanced Elo Rating System for College Football
Supports cross-division comparisons with historical calibration.
"""

from __future__ import annotations

import math
from dataclasses import dataclass
from typing import Dict, Optional

import numpy as np
import pandas as pd


@dataclass
class EloConfig:
    """Configuration for Elo rating system"""

    k_factor: float = 25.0
    home_advantage: float = 55.0
    mov_multiplier: float = 0.7
    mov_cap: float = 35.0
    season_carryover: float = 0.95

    # Division-specific starting ratings (calibrated from historical data)
    division_baselines: Dict[str, float] = None  # set in __post_init__

    def __post_init__(self) -> None:
        if self.division_baselines is None:
            # Canonical division keys used in this project:
            # fbs, fcs, ii (D2), iii (D3)
            self.division_baselines = {
                "fbs": 1500.0,
                "fcs": 1350.0,  # ~150 points below FBS (historical avg)
                "ii": 1200.0,   # D2
                "iii": 1100.0,  # D3
            }


class EloRatingSystem:
    """
    Advanced Elo rating system with:
    - Margin of victory adjustments
    - Cross-division-friendly baselines
    - Home field advantage
    - Season regression to mean
    - Simple calibration metrics tracking
    """

    def __init__(self, config: Optional[EloConfig] = None):
        self.config = config or EloConfig()
        self.ratings: Dict[str, float] = {}
        self.games_played: Dict[str, int] = {}

        # NEW: track a team's division so rankings can include it
        self.team_divisions: Dict[str, str] = {}

        # History used for calibration metrics
        self.history = []

    def _normalize_division(self, division: Optional[str]) -> str:
        """
        Normalize incoming division labels.

        This project sometimes uses:
        - fbs, fcs
        - ii / iii (CFBD-style for D2/D3)
        - d2 / d3 (human-style)
        """
        d = (division or "fbs").strip().lower()
        mapping = {
            "fbs": "fbs",
            "fcs": "fcs",
            "ii": "ii",
            "d2": "ii",
            "division ii": "ii",
            "iii": "iii",
            "d3": "iii",
            "division iii": "iii",
        }
        return mapping.get(d, d)

    def get_rating(self, team: str, division: str = "fbs") -> float:
        """Get current Elo rating for a team (creates team if unseen)."""
        div = self._normalize_division(division)

        if team not in self.ratings:
            baseline = self.config.division_baselines.get(div, self.config.division_baselines["fbs"])
            self.ratings[team] = float(baseline)
            self.games_played[team] = 0

        # Remember the division (first seen wins)
        if team not in self.team_divisions:
            self.team_divisions[team] = div

        return self.ratings[team]

    def expected_score(self, rating_a: float, rating_b: float, is_home: bool = False) -> float:
        """
        Calculate expected win probability for team A.

        P(A wins) = 1 / (1 + 10^((Rb - Ra - HA) / 400))
        where HA = home advantage in Elo points
        """
        diff = rating_a - rating_b
        if is_home:
            diff += self.config.home_advantage
        return 1.0 / (1.0 + 10.0 ** (-diff / 400.0))

    def margin_multiplier(self, point_diff: float) -> float:
        """
        Margin of victory multiplier:
        - capped (avoid crazy blowouts dominating)
        - logarithmic scaling (diminishing returns)
        """
        capped_margin = min(abs(point_diff), self.config.mov_cap)
        return math.log(capped_margin + 1) * self.config.mov_multiplier + 1.0

    def update_ratings(
        self,
        home_team: str,
        away_team: str,
        home_score: int,
        away_score: int,
        neutral: bool = False,
        home_division: str = "fbs",
        away_division: str = "fbs",
    ) -> Dict:
        """
        Update ratings after a game.

        Returns a dict with pre/post ratings and probabilities.
        """
        home_div = self._normalize_division(home_division)
        away_div = self._normalize_division(away_division)

        # Get current ratings (also stores division)
        home_rating_before = self.get_rating(home_team, home_div)
        away_rating_before = self.get_rating(away_team, away_div)

        # Actual result
        if home_score > away_score:
            actual_result = 1.0
        elif home_score < away_score:
            actual_result = 0.0
        else:
            actual_result = 0.5

        # Expected result
        is_home_advantage = not neutral
        expected_result = self.expected_score(home_rating_before, away_rating_before, is_home_advantage)

        # MOV multiplier
        point_diff = abs(home_score - away_score)
        mov_mult = self.margin_multiplier(point_diff)

        # Rating changes
        k_adjusted = self.config.k_factor * mov_mult
        home_change = k_adjusted * (actual_result - expected_result)
        away_change = -home_change

        # Update ratings
        self.ratings[home_team] = home_rating_before + home_change
        self.ratings[away_team] = away_rating_before + away_change

        # Track games played
        self.games_played[home_team] = self.games_played.get(home_team, 0) + 1
        self.games_played[away_team] = self.games_played.get(away_team, 0) + 1

        # Record history (used for calibration)
        game_result = {
            "home_team": home_team,
            "away_team": away_team,
            "home_division": home_div,
            "away_division": away_div,
            "home_score": int(home_score),
            "away_score": int(away_score),
            "home_rating_before": float(home_rating_before),
            "away_rating_before": float(away_rating_before),
            "home_rating_after": float(self.ratings[home_team]),
            "away_rating_after": float(self.ratings[away_team]),
            "home_change": float(home_change),
            "away_change": float(away_change),
            "expected": float(expected_result),
            "actual": float(actual_result),
            "neutral": bool(neutral),
            "mov_multiplier": float(mov_mult),
        }
        self.history.append(game_result)

        return game_result

    # Backwards/other-script compatibility (your repo scripts call process_game)
    def process_game(
        self,
        home_team: str,
        away_team: str,
        home_score: int,
        away_score: int,
        neutral: bool = False,
        home_division: str = "fbs",
        away_division: str = "fbs",
    ) -> Dict:
        return self.update_ratings(
            home_team=home_team,
            away_team=away_team,
            home_score=home_score,
            away_score=away_score,
            neutral=neutral,
            home_division=home_division,
            away_division=away_division,
        )

    def predict_game(
        self,
        home_team: str,
        away_team: str,
        neutral: bool = False,
        home_division: str = "fbs",
        away_division: str = "fbs",
    ) -> Dict:
        """Predict outcome of a future game."""
        home_rating = self.get_rating(home_team, home_division)
        away_rating = self.get_rating(away_team, away_division)

        is_home_advantage = not neutral
        home_win_prob = self.expected_score(home_rating, away_rating, is_home_advantage)
        away_win_prob = 1.0 - home_win_prob

        # Expected point spread (rough approximation)
        # 1 Elo point ≈ 0.03 points on the scoreboard
        rating_diff = home_rating - away_rating
        if is_home_advantage:
            rating_diff += self.config.home_advantage
        expected_spread = rating_diff * 0.03

        # Confidence based on rating gap
        rating_gap = abs(home_rating - away_rating)
        if rating_gap > 200:
            confidence = "very_high"
        elif rating_gap > 100:
            confidence = "high"
        elif rating_gap > 50:
            confidence = "medium"
        else:
            confidence = "low"

        return {
            "home_team": home_team,
            "away_team": away_team,
            "home_rating": round(home_rating, 1),
            "away_rating": round(away_rating, 1),
            "home_win_prob": round(home_win_prob * 100, 1),
            "away_win_prob": round(away_win_prob * 100, 1),
            "expected_spread": round(expected_spread, 1),
            "spread": round(expected_spread, 1),  # alias used by some API code
            "confidence": confidence,
            "neutral_site": neutral,
        }

    def get_rankings(self, min_games: int = 3) -> pd.DataFrame:
        """
        Get current rankings sorted by rating.
        IMPORTANT: Always returns a DataFrame with columns including 'division'
        so the API can filter without crashing.
        """
        rows = []
        for team, rating in self.ratings.items():
            games = self.games_played.get(team, 0)
            if games >= min_games:
                rows.append(
                    {
                        "team": team,
                        "division": self.team_divisions.get(team, "fbs"),
                        "rating": round(float(rating), 1),
                        "games_played": int(games),
                    }
                )

        if not rows:
            return pd.DataFrame(columns=["rank", "team", "division", "rating", "games_played"])

        df = pd.DataFrame(rows)
        df = df.sort_values("rating", ascending=False).reset_index(drop=True)
        df["rank"] = range(1, len(df) + 1)
        return df[["rank", "team", "division", "rating", "games_played"]]

    def apply_season_regression(self) -> None:
        """Apply regression to mean for a new season."""
        if not self.ratings:
            return

        mean_rating = float(np.mean(list(self.ratings.values())))
        for team in list(self.ratings.keys()):
            current = float(self.ratings[team])
            self.ratings[team] = (
                current * self.config.season_carryover
                + mean_rating * (1 - self.config.season_carryover)
            )

        # Reset games played
        self.games_played = {team: 0 for team in self.games_played}

    def get_calibration_metrics(self) -> Dict:
        """Calculate Brier score / log loss / accuracy from history."""
        if not self.history:
            return {"brier_score": None, "log_loss": None, "accuracy": None}

        expected_probs = [h["expected"] for h in self.history]
        actual_results = [h["actual"] for h in self.history]

        # Brier score
        brier_score = np.mean([(e - a) ** 2 for e, a in zip(expected_probs, actual_results)])

        # Log loss
        epsilon = 1e-15
        log_loss = -np.mean(
            [
                a * np.log(max(e, epsilon)) + (1 - a) * np.log(max(1 - e, epsilon))
                for e, a in zip(expected_probs, actual_results)
            ]
        )

        # Accuracy (favorite wins)
        correct = sum(
            1
            for e, a in zip(expected_probs, actual_results)
            if (e > 0.5 and a == 1.0) or (e < 0.5 and a == 0.0) or (e == 0.5 and a == 0.5)
        )
        accuracy = correct / len(expected_probs) if expected_probs else 0

        return {
            "brier_score": round(float(brier_score), 4),
            "log_loss": round(float(log_loss), 4),
            "accuracy": round(float(accuracy), 3),
            "games_evaluated": len(expected_probs),
        }


if __name__ == "__main__":
    print("🏈 Testing Elo Rating System")

    elo = EloRatingSystem()

    # Sample games
    elo.update_ratings("Georgia", "Alabama", 35, 24, neutral=False, home_division="fbs", away_division="fbs")
    elo.update_ratings("Montana", "Idaho", 42, 17, neutral=False, home_division="fcs", away_division="fbs")

    print("\nCurrent Rankings:")
    print(elo.get_rankings(min_games=0))

    print("\nPrediction for Oregon vs Georgia:")
    pred = elo.predict_game("Oregon", "Georgia", neutral=True)
    print(f"Win Probability: {pred['home_win_prob']}% - {pred['away_win_prob']}%")
    print(f"Expected Spread: {pred['expected_spread']}")

    print("\nModel Calibration:")
    print(elo.get_calibration_metrics())
