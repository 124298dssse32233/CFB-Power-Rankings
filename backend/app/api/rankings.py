"""
Rankings API Router - Builds Elo from CFBD games (cached + resilient)
"""
from fastapi import APIRouter, HTTPException, Query
from typing import Optional, Any
import asyncio
import logging
import math
from starlette.concurrency import run_in_threadpool

router = APIRouter()
logger = logging.getLogger(__name__)

# Cache so we don't rebuild Elo on every request
_ELO_CACHE = None
_CACHE_YEAR: Optional[int] = None
_BUILD_LOCK = asyncio.Lock()


def _get(obj: Any, *names: str):
    """Get a field from either a dict-like or an object with attributes."""
    if obj is None:
        return None
    if isinstance(obj, dict):
        for n in names:
            if n in obj:
                return obj.get(n)
        return None
    for n in names:
        if hasattr(obj, n):
            return getattr(obj, n)
    return None


def _is_nan(x: Any) -> bool:
    try:
        return isinstance(x, float) and math.isnan(x)
    except Exception:
        return False


def _parse_score(x: Any) -> Optional[int]:
    """Convert score to int if possible, else None."""
    if x is None or _is_nan(x):
        return None
    try:
        # handles int, float, numpy types, numeric strings
        return int(float(x))
    except Exception:
        return None


def _build_elo_for_year(year: int):
    """
    Fetch games from CFBD for all divisions and build an Elo model.
    Runs in a threadpool.
    """
    from app.models.elo_system import EloRatingSystem
    from app.services.cfbd_service import CFBDService

    cfbd = CFBDService()
    elo = EloRatingSystem()

    processed = 0
    skipped = 0

    for division in ["fbs", "fcs", "ii", "iii"]:
        games = cfbd.fetch_games(year, division)

        for game in games:
            # Try both object attrs and dict keys (also tolerate camelCase)
            home = _get(game, "home_team", "homeTeam")
            away = _get(game, "away_team", "awayTeam")
            hp = _get(game, "home_points", "homePoints")
            ap = _get(game, "away_points", "awayPoints")
            neutral = bool(_get(game, "neutral_site", "neutralSite") or False)

            home_score = _parse_score(hp)
            away_score = _parse_score(ap)

            # Only completed games with valid scores + teams
            if not home or not away or home_score is None or away_score is None:
                skipped += 1
                continue

            try:
                elo.process_game(
                    home_team=str(home),
                    away_team=str(away),
                    home_score=home_score,
                    away_score=away_score,
                    neutral=neutral,
                    home_division=division,
                    away_division=division,
                )
                processed += 1
            except Exception:
                skipped += 1

    logger.info(f"Elo build complete: processed={processed}, skipped={skipped}")

    if processed == 0:
        raise RuntimeError(
            "No completed games were processed. "
            "This usually means CFBD returned games without scores or your CFBD_API_KEY is wrong."
        )

    return elo


@router.get("")
async def get_rankings(
    division: Optional[str] = Query(default=None, description="fbs, fcs, ii, iii, or all"),
    year: int = Query(default=2024, ge=1869, le=2100),
    min_games: int = Query(default=1, ge=0, le=20),
    refresh: bool = Query(default=False, description="Force rebuild Elo from CFBD"),
):
    """
    Returns rankings as a list for the frontend.
    Builds Elo from CFBD games once (per year) and caches it.
    """
    global _ELO_CACHE, _CACHE_YEAR

    try:
        async with _BUILD_LOCK:
            if refresh or _ELO_CACHE is None or _CACHE_YEAR != year:
                logger.info(f"Building Elo cache for year={year} (refresh={refresh})")
                _ELO_CACHE = await run_in_threadpool(_build_elo_for_year, year)
                _CACHE_YEAR = year

        elo = _ELO_CACHE
        rankings_df = elo.get_rankings(min_games=min_games)

        if division and division.lower() not in ["all", "none"]:
            rankings_df = rankings_df[rankings_df["division"].str.lower() == division.lower()]

        result = []
        for _, row in rankings_df.iterrows():
            result.append(
                {
                    "rank": int(row["rank"]),
                    "team": str(row["team"]),
                    "division": str(row["division"]).upper(),
                    "rating": float(row["rating"]),
                    "games_played": int(row["games_played"]),
                    "change": 0,
                }
            )

        return result

    except Exception as e:
        logger.exception("Error in /rankings")
        raise HTTPException(status_code=500, detail=f"Error fetching rankings: {str(e)}")
