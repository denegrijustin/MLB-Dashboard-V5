
from __future__ import annotations

from dataclasses import dataclass
from typing import Any

import requests

BASE_URL = "https://statsapi.mlb.com/api/v1"
TIMEOUT = 30
DEFAULT_HEADERS = {
    "User-Agent": "Mozilla/5.0 (compatible; StreamlitMLBDashboard/1.0)",
    "Accept": "application/json,text/plain,*/*",
}

FALLBACK_TEAMS = [
    {"id": 108, "name": "Los Angeles Angels", "abbreviation": "LAA", "league": {"id": 103}},
    {"id": 109, "name": "Arizona Diamondbacks", "abbreviation": "AZ", "league": {"id": 104}},
    {"id": 110, "name": "Baltimore Orioles", "abbreviation": "BAL", "league": {"id": 103}},
    {"id": 111, "name": "Boston Red Sox", "abbreviation": "BOS", "league": {"id": 103}},
    {"id": 112, "name": "Chicago Cubs", "abbreviation": "CHC", "league": {"id": 104}},
    {"id": 113, "name": "Cincinnati Reds", "abbreviation": "CIN", "league": {"id": 104}},
    {"id": 114, "name": "Cleveland Guardians", "abbreviation": "CLE", "league": {"id": 103}},
    {"id": 115, "name": "Colorado Rockies", "abbreviation": "COL", "league": {"id": 104}},
    {"id": 116, "name": "Detroit Tigers", "abbreviation": "DET", "league": {"id": 103}},
    {"id": 117, "name": "Houston Astros", "abbreviation": "HOU", "league": {"id": 103}},
    {"id": 118, "name": "Kansas City Royals", "abbreviation": "KC", "league": {"id": 103}},
    {"id": 119, "name": "Los Angeles Dodgers", "abbreviation": "LAD", "league": {"id": 104}},
    {"id": 120, "name": "Washington Nationals", "abbreviation": "WSH", "league": {"id": 104}},
    {"id": 121, "name": "New York Mets", "abbreviation": "NYM", "league": {"id": 104}},
    {"id": 133, "name": "Oakland Athletics", "abbreviation": "ATH", "league": {"id": 103}},
    {"id": 134, "name": "Pittsburgh Pirates", "abbreviation": "PIT", "league": {"id": 104}},
    {"id": 135, "name": "San Diego Padres", "abbreviation": "SD", "league": {"id": 104}},
    {"id": 136, "name": "Seattle Mariners", "abbreviation": "SEA", "league": {"id": 103}},
    {"id": 137, "name": "San Francisco Giants", "abbreviation": "SF", "league": {"id": 104}},
    {"id": 138, "name": "St. Louis Cardinals", "abbreviation": "STL", "league": {"id": 104}},
    {"id": 139, "name": "Tampa Bay Rays", "abbreviation": "TB", "league": {"id": 103}},
    {"id": 140, "name": "Texas Rangers", "abbreviation": "TEX", "league": {"id": 103}},
    {"id": 141, "name": "Toronto Blue Jays", "abbreviation": "TOR", "league": {"id": 103}},
    {"id": 142, "name": "Minnesota Twins", "abbreviation": "MIN", "league": {"id": 103}},
    {"id": 143, "name": "Philadelphia Phillies", "abbreviation": "PHI", "league": {"id": 104}},
    {"id": 144, "name": "Atlanta Braves", "abbreviation": "ATL", "league": {"id": 104}},
    {"id": 145, "name": "Chicago White Sox", "abbreviation": "CWS", "league": {"id": 103}},
    {"id": 146, "name": "Miami Marlins", "abbreviation": "MIA", "league": {"id": 104}},
    {"id": 147, "name": "New York Yankees", "abbreviation": "NYY", "league": {"id": 103}},
    {"id": 158, "name": "Milwaukee Brewers", "abbreviation": "MIL", "league": {"id": 104}},
]

class MLBApiError(RuntimeError):
    pass


@dataclass
class MLBClient:
    session: requests.Session | None = None

    def __post_init__(self):
        if self.session is None:
            self.session = requests.Session()
        self.session.headers.update(DEFAULT_HEADERS)

    def _get(self, path: str, params: dict[str, Any] | None = None) -> dict[str, Any]:
        url = f"{BASE_URL}{path}"
        try:
            response = self.session.get(url, params=params, timeout=TIMEOUT)
            response.raise_for_status()
            return response.json()
        except requests.HTTPError as exc:
            status = exc.response.status_code if exc.response is not None else 'unknown'
            body = ''
            try:
                body = exc.response.text[:300] if exc.response is not None else ''
            except Exception:
                body = ''
            raise MLBApiError(f"MLB API HTTP {status} for {path}. {body}") from exc
        except requests.RequestException as exc:
            raise MLBApiError(f"MLB API request failed for {path}: {exc}") from exc

    def get_teams(self) -> list[dict[str, Any]]:
        try:
            data = self._get("/teams", {"sportId": 1})
            teams = data.get("teams", [])
            return teams or FALLBACK_TEAMS
        except MLBApiError:
            return FALLBACK_TEAMS

    def get_team(self, team_id: int) -> dict[str, Any] | None:
        teams = self.get_teams()
        return next((team for team in teams if team["id"] == team_id), None)

    def get_schedule(self, team_id: int, season: int, start_date: str | None = None, end_date: str | None = None) -> list[dict[str, Any]]:
        params: dict[str, Any] = {"sportId": 1, "teamId": team_id, "season": season}
        if start_date:
            params["startDate"] = start_date
        if end_date:
            params["endDate"] = end_date
        data = self._get("/schedule", params)
        games: list[dict[str, Any]] = []
        for day in data.get("dates", []):
            games.extend(day.get("games", []))
        return games

    def get_standings(self, league_id: int, season: int) -> dict[str, Any]:
        return self._get("/standings", {"leagueId": league_id, "season": season})

    def get_wild_card(self, league_id: int, season: int) -> dict[str, Any]:
        return self._get("/standings/wildCard", {"leagueId": league_id, "season": season})

    def get_game_feed(self, game_pk: int) -> dict[str, Any]:
        return self._get(f"/game/{game_pk}/feed/live")

    def get_boxscore(self, game_pk: int) -> dict[str, Any]:
        return self._get(f"/game/{game_pk}/boxscore")

    def get_linescore(self, game_pk: int) -> dict[str, Any]:
        return self._get(f"/game/{game_pk}/linescore")

    def get_play_by_play(self, game_pk: int) -> dict[str, Any]:
        return self._get(f"/game/{game_pk}/playByPlay")
