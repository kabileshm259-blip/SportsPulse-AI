
"""
football.py - SportsPulse AI

Fetches the latest completed football matches from the API-SPORTS Football API.
Returns clean, structured match data for downstream summarization via Amazon Bedrock.

Each match dictionary includes team names, individual scores, a formatted score
string (e.g. "2-1"), winner, league info, and match status.
"""

import os
import logging
from typing import Any

import requests

logger = logging.getLogger(__name__)
logger.setLevel(logging.INFO)

BASE_URL = os.getenv(
    "FOOTBALL_API_URL",
    "https://v3.football.api-sports.io"
)
FIXTURES_ENDPOINT = f"{BASE_URL}/fixtures"
REQUEST_TIMEOUT = 10


def _get_api_key() -> str | None:
    """Retrieve the API key from environment variables."""
    key = os.environ.get("SPORTS_API_KEY")
    if not key:
        logger.error("SPORTS_API_KEY environment variable is not set.")
        return None
    return key


def _fetch_fixtures(api_key: str) -> list[dict[str, Any]]:
    """Fetch the last 2 completed fixtures from API-SPORTS.

    Args:
        api_key: The API-SPORTS authentication key.

    Returns:
        A list of raw fixture dictionaries, or an empty list on failure.
    """
    headers = {"x-apisports-key": api_key}
    params = {"last": "2"}

    try:
        response = requests.get(
            FIXTURES_ENDPOINT,
            headers=headers,
            params=params,
            timeout=REQUEST_TIMEOUT,
        )
    except requests.exceptions.Timeout:
        logger.error("Request to API-SPORTS timed out.")
        return []
    except requests.exceptions.RequestException as exc:
        logger.error("Network error while contacting API-SPORTS: %s", exc)
        return []

    if response.status_code == 429:
        logger.warning("API rate limit exceeded. Retry later.")
        return []

    if response.status_code != 200:
        logger.error("HTTP %d received from API-SPORTS.", response.status_code)
        return []

    try:
        data = response.json()
    except ValueError:
        logger.error("Invalid JSON received from API-SPORTS.")
        return []

    if data.get("errors"):
        logger.error("API returned errors: %s", data["errors"])
        return []

    fixtures = data.get("response")
    if not fixtures:
        logger.warning("API returned an empty response payload.")
        return []

    return fixtures


def _parse_fixture(fixture: dict[str, Any]) -> dict[str, Any]:
    """Parse a single raw fixture into a clean match dictionary.

    Args:
        fixture: A single fixture object from the API response.

    Returns:
        A structured dictionary containing league, teams, individual scores,
        a formatted score string (e.g. "2-1"), winner, date, league logo,
        and match status.
    """
    league_data = fixture.get("league", {})
    league = league_data.get("name", "Unknown")
    league_logo = league_data.get("logo", "")
    teams = fixture.get("teams", {})
    goals = fixture.get("goals", {})
    fixture_info = fixture.get("fixture", {})

    home_team = teams.get("home", {}).get("name", "Unknown")
    away_team = teams.get("away", {}).get("name", "Unknown")
    home_score = goals.get("home", 0)
    away_score = goals.get("away", 0)

    if teams.get("home", {}).get("winner"):
        winner = home_team
    elif teams.get("away", {}).get("winner"):
        winner = away_team
    else:
        winner = "Draw"

    date = fixture_info.get("date", "Unknown")
    status = fixture_info.get("status", {}).get("long", "Finished")

    return {
        "league": league,
        "league_logo": league_logo,
        "home_team": home_team,
        "away_team": away_team,
        "home_score": home_score,
        "away_score": away_score,
        "score": f"{home_score}-{away_score}",
        "winner": winner,
        "date": date,
        "status": status,
    }


def get_latest_football_matches() -> list[dict[str, Any]]:
    """Fetch and return the latest completed football matches.

    Public entry point for the module. Retrieves the most recent finished
    fixtures and returns them as a list of structured dictionaries ready
    for summarization by Amazon Bedrock.

    Each dictionary includes individual scores (home_score, away_score),
    a formatted score string (e.g. "2-1"), and match metadata.

    Returns:
        A list of match dictionaries, or an empty list on any failure.
    """
    api_key = _get_api_key()
    if not api_key:
        return []

    logger.info("Fetching latest completed football fixtures from API-SPORTS.")
    fixtures = _fetch_fixtures(api_key)

    if not fixtures:
        return []

    matches = [_parse_fixture(f) for f in fixtures]
    logger.info("Successfully parsed %d match(es).", len(matches))
    return matches

