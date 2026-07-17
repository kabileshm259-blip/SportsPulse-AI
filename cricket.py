
"""
cricket.py - SportsPulse AI

Fetches the latest completed cricket matches from the API-SPORTS Cricket API.
Returns clean, structured match data for downstream summarization via Amazon Bedrock.

Each match dictionary includes team names, individual scores, a formatted score
string (e.g. "250-180"), winner, league info, and match status.
"""

import os
import logging
from typing import Any

import requests

logger = logging.getLogger(__name__)
logger.setLevel(logging.INFO)

BASE_URL = os.getenv(
    "CRICKET_API_URL",
    "https://v1.cricket.api-sports.io"
)
FIXTURES_ENDPOINT = f"{BASE_URL}/fixtures"
REQUEST_TIMEOUT = 10

# Statuses indicating no definitive winner can be determined
_NO_WINNER_STATUSES = {"ABD", "CANC", "NR", "INT", "AWD"}


def _get_api_key() -> str | None:
    """Retrieve the API key from environment variables."""
    key = os.environ.get("SPORTS_API_KEY")
    if not key:
        logger.error("SPORTS_API_KEY environment variable is not set.")
        return None
    return key


def _fetch_fixtures(api_key: str) -> list[dict[str, Any]]:
    """Fetch the last 2 completed fixtures from API-SPORTS Cricket.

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
        logger.error("Request to API-SPORTS Cricket timed out.")
        return []
    except requests.exceptions.RequestException as exc:
        logger.error("Network error while contacting API-SPORTS Cricket: %s", exc)
        return []

    if response.status_code == 429:
        logger.warning("API rate limit exceeded. Retry later.")
        return []

    if response.status_code != 200:
        logger.error("HTTP %d received from API-SPORTS Cricket.", response.status_code)
        return []

    try:
        data = response.json()
    except ValueError:
        logger.error("Invalid JSON received from API-SPORTS Cricket.")
        return []

    if data.get("errors"):
        logger.error("API returned errors: %s", data["errors"])
        return []

    fixtures = data.get("response")
    if not fixtures:
        logger.warning("API returned an empty response payload.")
        return []

    return fixtures


def _determine_winner(
    teams: dict[str, Any],
    scores: dict[str, Any],
    status_short: str,
    status_long: str,
) -> str:
    """Determine the match winner using the best available information.

    Priority:
        1. If the match status indicates no result (Abandoned, No Result,
           Cancelled), return the appropriate status label.
        2. If the API provides an explicit winner flag on teams, use it.
        3. Fall back to comparing total runs scored.
        4. If scores are equal, return "Tie".

    Args:
        teams: The teams object from the API response.
        scores: The scores object from the API response.
        status_short: The short status code (e.g. "FT", "ABD", "NR").
        status_long: The long status description.

    Returns:
        The winner team name, or a status string like "No Result",
        "Abandoned", "Tie", or "Draw".
    """
    # Handle non-result statuses first
    if status_short in _NO_WINNER_STATUSES:
        status_map = {
            "ABD": "Abandoned",
            "CANC": "Abandoned",
            "NR": "No Result",
            "INT": "No Result",
            "AWD": "Awarded",
        }
        return status_map.get(status_short, status_long)

    # Check for explicit winner flag from the API (mirrors football API pattern)
    home_data = teams.get("home", {})
    away_data = teams.get("away", {})

    if home_data.get("winner") is True:
        return home_data.get("name", "Home")
    if away_data.get("winner") is True:
        return away_data.get("name", "Away")

    # Fall back to comparing total runs
    home_score = scores.get("home", {}).get("total") or 0
    away_score = scores.get("away", {}).get("total") or 0

    if home_score > away_score:
        return home_data.get("name", "Home")
    if away_score > home_score:
        return away_data.get("name", "Away")

    # Equal scores — distinguish Tie from Draw based on status context
    if "draw" in status_long.lower():
        return "Draw"
    return "Tie"


def _parse_fixture(fixture: dict[str, Any]) -> dict[str, Any]:
    """Parse a single raw cricket fixture into a clean match dictionary.

    Args:
        fixture: A single fixture object from the API response.

    Returns:
        A structured dictionary containing league, teams, individual scores,
        a formatted score string (e.g. "250-180"), winner, date, league logo,
        and match status.
    """
    league_data = fixture.get("league", {})
    league = league_data.get("name", "Unknown")
    league_logo = league_data.get("logo", "")

    teams = fixture.get("teams", {})
    scores = fixture.get("scores", {})
    fixture_info = fixture.get("fixture", {})

    home_team = teams.get("home", {}).get("name", "Unknown")
    away_team = teams.get("away", {}).get("name", "Unknown")

    home_score = scores.get("home", {}).get("total") or 0
    away_score = scores.get("away", {}).get("total") or 0

    status_data = fixture_info.get("status", {})
    status_short = status_data.get("short", "FT")
    status_long = status_data.get("long", "Finished")

    winner = _determine_winner(teams, scores, status_short, status_long)

    date = fixture_info.get("date", "Unknown")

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
        "status": status_long,
    }


def get_latest_cricket_matches() -> list[dict[str, Any]]:
    """Fetch and return the latest completed cricket matches.

    Public entry point for the module. Retrieves the most recent finished
    cricket fixtures and returns them as a list of structured dictionaries
    ready for summarization by Amazon Bedrock.

    Each dictionary includes individual scores (home_score, away_score),
    a formatted score string (e.g. "250-180"), and match metadata.

    Returns:
        A list of match dictionaries, or an empty list on any failure.
    """
    api_key = _get_api_key()
    if not api_key:
        return []

    logger.info("Fetching latest completed cricket fixtures from API-SPORTS.")
    fixtures = _fetch_fixtures(api_key)

    if not fixtures:
        return []

    matches = [_parse_fixture(f) for f in fixtures]
    logger.info("Successfully parsed %d cricket match(es).", len(matches))
    return matches

