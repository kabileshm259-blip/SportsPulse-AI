
"""
email_sender.py - SportsPulse AI

Sends the generated sports newsletter to subscribers using Amazon SES.
Receives the newsletter text from bedrock.py and delivers it as a plain
text email via the SES SendEmail API.
"""

import os
import logging
from typing import Any

import boto3
from botocore.exceptions import ClientError

logger = logging.getLogger(__name__)
logger.setLevel(logging.INFO)

AWS_REGION = os.getenv("AWS_REGION", "eu-north-1")
SENDER_EMAIL = os.environ.get("SENDER_EMAIL", "")
RECIPIENT_EMAIL = os.environ.get("RECIPIENT_EMAIL", "")

ses_client = boto3.client("ses", region_name=AWS_REGION)


def _validate_environment() -> None:
    """Verify that required environment variables are set.

    Raises:
        ValueError: If SENDER_EMAIL or RECIPIENT_EMAIL is missing.
    """
    if not SENDER_EMAIL:
        logger.error("SENDER_EMAIL environment variable is not set.")
        raise ValueError("SENDER_EMAIL environment variable is not set.")

    if not RECIPIENT_EMAIL:
        logger.error("RECIPIENT_EMAIL environment variable is not set.")
        raise ValueError("RECIPIENT_EMAIL environment variable is not set.")


def _send_email(subject: str, body: str) -> dict[str, Any]:
    """Send a plain text email via Amazon SES.

    Args:
        subject: The email subject line.
        body: The plain text email body (newsletter content).

    Returns:
        The SES API response dictionary.

    Raises:
        ClientError: If the SES API call fails.
    """
    logger.info("Sending email from %s to %s.", SENDER_EMAIL, RECIPIENT_EMAIL)

    response = ses_client.send_email(
        Source=SENDER_EMAIL,
        Destination={
            "ToAddresses": [RECIPIENT_EMAIL],
        },
        Message={
            "Subject": {
                "Data": subject,
                "Charset": "UTF-8",
            },
            "Body": {
                "Text": {
                    "Data": body,
                    "Charset": "UTF-8",
                },
            },
        },
    )

    message_id = response.get("MessageId", "Unknown")
    logger.info("Email sent successfully. MessageId: %s", message_id)

    return response


def send_newsletter(subject: str, body: str) -> dict[str, Any]:
    """Send the sports newsletter via Amazon SES.

    Public entry point for the module. Validates environment configuration,
    then sends the newsletter as a plain text email.

    Args:
        subject: The email subject line.
        body: The plain text newsletter content from bedrock.py.

    Returns:
        The SES API response dictionary.

    Raises:
        ValueError: If required environment variables are missing.
        ClientError: If the SES API call fails.
    """
    try:
        _validate_environment()
        response = _send_email(subject, body)
    except ValueError as exc:
        logger.error("Environment validation failed: %s", exc)
        raise
    except ClientError as exc:
        logger.error("SES API error: %s", exc)
        raise
    except Exception as exc:
        logger.error("Unexpected error during email delivery: %s", exc)
        raise

    return response

