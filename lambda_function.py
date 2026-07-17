
"""
lambda_function.py - SportsPulse AI

AWS Lambda handler that orchestrates the daily sports newsletter pipeline.
Fetches latest results from football, cricket, and Formula 1 modules,
generates a newsletter via Amazon Bedrock, and delivers it via Amazon SES.

This file contains NO business logic. It only orchestrates existing modules.
"""

import logging
from datetime import datetime, timezone
from typing import Any

from botocore.exceptions import ClientError

from football import get_latest_football_matches
from cricket import get_latest_cricket_matches
from formula1 import get_latest_formula1_race
from bedrock import generate_sports_newsletter
from ses_email import send_newsletter

logger = logging.getLogger()
logger.setLevel(logging.INFO)


def lambda_handler(event: dict[str, Any], context: Any) -> dict[str, Any]:
    """AWS Lambda entry point for SportsPulse AI.

    Orchestrates the full newsletter pipeline:
        1. Fetch latest sports data from all modules.
        2. Generate a newsletter using Amazon Bedrock.
        3. Send the newsletter via Amazon SES.

    Args:
        event: The Lambda event payload (unused).
        context: The Lambda runtime context (unused).

    Returns:
        A dictionary with statusCode and body indicating success or failure.
    """
    logger.info("SportsPulse AI started.")

    try:
        # Fetch latest sports data
        football_matches = get_latest_football_matches()
        cricket_matches = get_latest_cricket_matches()
        formula1_races = get_latest_formula1_race()

        logger.info(
            "Data fetched - Football: %d, Cricket: %d, Formula 1: %d",
            len(football_matches),
            len(cricket_matches),
            len(formula1_races),
        )

        # Generate newsletter via Bedrock
        newsletter = generate_sports_newsletter(
            football_matches=football_matches,
            cricket_matches=cricket_matches,
            formula1_races=formula1_races,
        )

        # Build subject with today's date
        today = datetime.now(timezone.utc).strftime("%B %d, %Y")
        subject = f"SportsPulse AI | Daily Sports Brief | {today}"

        # Send via SES
        send_newsletter(subject=subject, body=newsletter)

        logger.info("Sports newsletter sent successfully.")

        return {
            "statusCode": 200,
            "body": "Sports newsletter sent successfully.",
        }

    except ClientError as exc:
        logger.error("AWS service error: %s", exc)
        return {
            "statusCode": 500,
            "body": "Failed to send sports newsletter.",
        }

    except ValueError as exc:
        logger.error("Validation error: %s", exc)
        return {
            "statusCode": 500,
            "body": "Failed to send sports newsletter.",
        }

    except Exception as exc:
        logger.error("Unexpected error: %s", exc)
        return {
            "statusCode": 500,
            "body": "Failed to send sports newsletter.",
        }

