from __future__ import annotations

import os
from typing import Any, Dict, List, Optional

import cfbd
from dotenv import load_dotenv

load_dotenv()


def _to_dict(obj: Any) -> Dict[str, Any]:
    """Convert cfbd model objects (or dicts) to plain dicts."""
    if obj is None:
        return {}
    if isinstance(obj, dict):
        return obj
    if hasattr(obj, "to_dict") and callable(getattr(obj, "to_dict")):
        try:
            return obj.to_dict()
        except Exception:
            pass

    out: Dict[str, Any] = {}
    for k in dir(obj):
        if k.startswith("_"):
            continue
        try:
            v = getattr(obj, k)
        except Exception:
            continue
        if isinstance(v, (str, int, float, bool)) or v is None:
            out[k] = v
    return out


class CFBDService:
    def __init__(self) -> None:
        token = os.getenv("CFBD_API_KEY") or os.getenv("BEARER_TOKEN")
        if not token:
            raise RuntimeError("Missing CFBD_API_KEY in backend/.env")

        # Support multiple cfbd client versions
        # Newer: Configuration(access_token=...)
        try:
            self.configuration = cfbd.Configuration(access_token=token)  # type: ignore
            return
        except TypeError:
            pass

        cfg = cfbd.Configuration()

        # Some versions have attribute access_token
        if hasattr(cfg, "access_token"):
            try:
                cfg.access_token = token  # type: ignore
                self.configuration = cfg
                return
            except Exception:
                pass

        # Older OpenAPI auth: api_key + prefix
        if not hasattr(cfg, "api_key") or cfg.api_key is None:
            cfg.api_key = {}
        if not hasattr(cfg, "api_key_prefix") or cfg.api_key_prefix is None:
            cfg.api_key_prefix = {}

        # Common auth header names for generated clients
        cfg.api_key["Authorization"] = token
        cfg.api_key_prefix["Authorization"] = "Bearer"
        cfg.api_key["bearerAuth"] = token
        cfg.api_key_prefix["bearerAuth"] = "Bearer"

        self.configuration = cfg

    def _call_get_games(self, **kwargs: Any) -> List[Dict[str, Any]]:
        """
        Call GamesApi.get_games with kwarg fallbacks and without using
        ApiClient as a context manager (older cfbd clients).
        """
        attempts: List[Dict[str, Any]] = []

        # 1) as-is
        attempts.append(dict(kwargs))

        # 2) season_type -> seasonType
        if "season_type" in kwargs and "seasonType" not in kwargs:
            alt = dict(kwargs)
            alt["seasonType"] = alt.pop("season_type")
            attempts.append(alt)

        # 3) classification -> division
        if "classification" in kwargs and "division" not in kwargs:
            alt = dict(kwargs)
            alt["division"] = alt.pop("classification")
            attempts.append(alt)

        # 4) both changes
        if "season_type" in kwargs and "classification" in kwargs:
            alt = dict(kwargs)
            alt["seasonType"] = alt.pop("season_type")
            alt["division"] = alt.pop("classification")
            attempts.append(alt)

        last_type_error: Optional[Exception] = None

        api_client = cfbd.ApiClient(self.configuration)
        try:
            api = cfbd.GamesApi(api_client)
            for attempt in attempts:
                try:
                    games = api.get_games(**attempt)
                    return [_to_dict(g) for g in (games or [])]
                except TypeError as e:
                    last_type_error = e
                    continue
        finally:
            try:
                api_client.close()
            except Exception:
                pass

        if last_type_error:
            raise RuntimeError(f"CFBD client kwargs mismatch: {last_type_error}")

        return []

    def fetch_games(self, year: int, division: str = "fbs") -> List[Dict[str, Any]]:
        div = division.strip().lower()
        print(f"Fetching {div.upper()} games for {year}...")

        games = self._call_get_games(
            year=year,
            season_type="both",
            classification=div,
        )

        print(f"✓ Fetched {len(games)} {div.upper()} games")
        return games
