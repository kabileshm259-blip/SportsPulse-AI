
"""
bedrock.py - SportsPulse AI

Generates a professional daily sports newsletter using Amazon Bedrock.
Receives structured match data from football.py, cricket.py, and formula1.py,
builds a prompt, and returns a polished newsletter string ready for delivery
via Amazon SES.
"""

import os
import logging
from typing import Any

import boto3
from botocore.exceptions import ClientError

logger = logging.getLogger(__name__)
logger.setLevel(logging.INFO)

MODEL_ID = os.environ.get("MODEL_ID", "eu.amazon.nova-lite-v1:0")
AWS_REGION = os.getenv("AWS_REGION", "eu-north-1")

bedrock_client = boto3.client("bedrock-runtime", region_name=AWS_REGION)


def _build_prompt(
    football_matches: list[dict[str, Any]],
    cricket_matches: list[dict[str, Any]],
    formula1_races: list[dict[str, Any]],
) -> str:
    """Build the newsletter generation prompt with structured sports data.

    Args:
        football_matches: Parsed match data from football.py.
        cricket_matches: Parsed match data from cricket.py.
        formula1_races: Parsed race data from formula1.py.

    Returns:
        A formatted prompt string for the Bedrock model.
    """
    prompt = (
        "You are SportsPulse AI, a professional ESPN-caliber sports journalist "
        "known for engaging, insightful match reporting.\n\n"
        "Write a concise daily sports newsletter with the following sections:\n\n"
        "Football\n"
        "Cricket\n"
        "Formula 1\n\n"
        "Writing style:\n"
        "- Write like a seasoned ESPN sports journalist.\n"
        "- Focus on key moments and turning points in each match.\n"
        "- Highlight standout individual performances.\n"
        "- Mention championship or tournament implications where relevant.\n"
        "- Make summaries engaging, vivid, and factual.\n"
        "- Do not simply repeat raw scores or statistics.\n"
        "- Weave the score naturally into the narrative.\n\n"
        "Formatting rules:\n"
        "- Keep each section under 80 words.\n"
        "- Plain text only.\n"
        "- No markdown.\n"
        "- No HTML.\n"
        "- No emojis.\n"
        "- Friendly but professional tone.\n"
        "- End with a short Have a great day message.\n"
        "- Maximum 350 words total.\n\n"
        "Here is today's sports data:\n\n"
        "--- FOOTBALL ---\n"
        f"{_format_section(football_matches)}\n\n"
        "--- CRICKET ---\n"
        f"{_format_section(cricket_matches)}\n\n"
        "--- FORMULA 1 ---\n"
        f"{_format_section(formula1_races)}\n"
    )

    return prompt


def _format_section(data: list[dict[str, Any]]) -> str:
    """Format a list of match/race dictionaries into readable text for the prompt.

    Each item is formatted as labeled key-value pairs with blank lines between
    entries, improving prompt readability for the model.

    Args:
        data: A list of structured dictionaries from a sport module.

    Returns:
        A formatted string representation of the data, or a fallback message.
    """
    if not data:
        return "No data available for this section."

    formatted_items = []
    for item in data:
        lines = []
        for key, value in item.items():
            if value:
                label = key.replace("_", " ").title()
                lines.append(f"{label}: {value}")
        formatted_items.append("\n".join(lines))

    return "\n\n".join(formatted_items)


def _generate_newsletter(prompt: str) -> str:
    """Send the prompt to Amazon Bedrock and return the generated newsletter.

    Uses the Bedrock Converse API with the configured model.

    Args:
        prompt: The fully constructed newsletter prompt.

    Returns:
        The generated newsletter text.

    Raises:
        ValueError: If the response structure is invalid or empty.
        ClientError: If the Bedrock API call fails.
    """
    logger.info("Invoking Bedrock model: %s", MODEL_ID)

    response = bedrock_client.converse(
        modelId=MODEL_ID,
        messages=[
            {
                "role": "user",
                "content": [{"text": prompt}],
            }
        ],
        inferenceConfig={
            "temperature": 0.4,
            "topP": 0.9,
            "maxTokens": 1200,
        },
    )

    # Safely extract the generated text
    try:
        output_text = response["output"]["message"]["content"][0]["text"]
    except (KeyError, IndexError, TypeError) as exc:
        logger.error("Invalid response structure from Bedrock: %s", exc)
        raise ValueError("Bedrock returned an invalid or empty response.") from exc

    if not output_text.strip():
        logger.error("Bedrock returned an empty newsletter.")
        raise ValueError("Bedrock returned an empty newsletter.")

    logger.info("Newsletter generated successfully (%d characters).", len(output_text))
    return output_text.strip()


def generate_sports_newsletter(
    football_matches: list[dict[str, Any]],
    cricket_matches: list[dict[str, Any]],
    formula1_races: list[dict[str, Any]],
) -> str:
    """Generate a professional daily sports newsletter using Amazon Bedrock.

    Public entry point for the module. Builds a prompt from structured sports
    data and invokes the Bedrock Converse API to produce a polished newsletter.

    Args:
        football_matches: Parsed match data from football.py.
        cricket_matches: Parsed match data from cricket.py.
        formula1_races: Parsed race data from formula1.py.

    Returns:
        The generated newsletter as a plain text string.

    Raises:
        ClientError: If the Bedrock API call fails.
        ValueError: If the response is invalid or empty.
    """
    logger.info("Building sports newsletter prompt.")
    prompt = _build_prompt(football_matches, cricket_matches, formula1_races)

    try:
        newsletter = _generate_newsletter(prompt)
    except ClientError as exc:
        logger.error("Bedrock API error: %s", exc)
        raise
    except ValueError as exc:
        logger.error("Newsletter generation failed: %s", exc)
        raise
    except Exception as exc:
        logger.error("Unexpected error during newsletter generation: %s", exc)
        raise

    return newsletter

