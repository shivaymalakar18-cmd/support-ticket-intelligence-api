
# app/services/analyzer.py

import json
import time
import uuid

from app.schemas.response import TicketResponse
from app.schemas.enums import CategoryEnum, PriorityEnum, SentimentEnum
from app.services.llm import call_llm
from app.services.prompt_builder import build_prompt
from app.services.rules import apply_rules
from app.utils.logger import logger


import re

def _clean_llm_output(text: str) -> str:
    """
    Cleans LLM output:
    - Extracts JSON/content inside ```json ... ``` or ``` ... ```
    - Handles uppercase/lowercase (JSON, json, Json)
    - Ignores extra text before/after code block
    - Removes extra whitespaces
    """

    if not text:
        return ""

    text = text.strip()

    # Extract content inside code block if present
    match = re.search(
        r"```(?:json)?\s*(.*?)\s*```",
        text,
        re.IGNORECASE | re.DOTALL
    )

    if match:
        return match.group(1).strip()

    return text.strip()


def analyze_ticket_logic(ticket, base_prompt):
    start_time = time.time()

    # request id uses for logging
    request_id = str(uuid.uuid4())

    logger.info(f"[{request_id}] Ticket received: {ticket.ticket_id}")

    # it build prompt -> combine pre-build prompt and user request ticket
    prompt = build_prompt(base_prompt, ticket)

    fallback_used = False

    # First Attempt (LLM Call Safe)
    try:
        raw_output = call_llm(prompt)
    except Exception as e:
        logger.error(f"[{request_id}] LLM call failed (first attempt): {str(e)}")

        fallback_used = True

        return TicketResponse(
            category=CategoryEnum.other,
            priority=PriorityEnum.medium,
            sentiment=SentimentEnum.neutral,
            summary="We could not process the ticket due to a temporary issue.",
            draft_reply="Thank you for reaching out. Our team will review your request and get back to you shortly.",
            needs_human_review=True,
            review_reason="LLM service unavailable",
            confidence_score=0.0
        )

    # Parse Attempt (convert row data into structured form (use validation))
    try:
        cleaned = _clean_llm_output(raw_output)
        data = json.loads(cleaned)
        result = TicketResponse(**data)

    except Exception:
        # when LLM response is not validate then use retry machenism (LLM Call Retry)
        logger.warning(f"[{request_id}] First attempt failed, retrying...")

        # Retry LLM Call
        try:
            raw_output = call_llm(prompt)
        except Exception as e:
            logger.error(f"[{request_id}] LLM call failed (retry): {str(e)}")

            fallback_used = True

            return TicketResponse(
                category=CategoryEnum.other,
                priority=PriorityEnum.medium,
                sentiment=SentimentEnum.neutral,
                summary="We could not process the ticket due to a temporary issue.",
                draft_reply="Thank you for reaching out. Our team will review your request and get back to you shortly.",
                needs_human_review=True,
                review_reason="LLM service unavailable after retry",
                confidence_score=0.0
            )

        # Retry Parse
        try:
            cleaned = _clean_llm_output(raw_output)
            data = json.loads(cleaned)
            result = TicketResponse(**data)

        except Exception:
            logger.error(f"[{request_id}] LLM failed after retry, using fallback")

            fallback_used = True

            result = TicketResponse(
                category=CategoryEnum.other,
                priority=PriorityEnum.medium,
                sentiment=SentimentEnum.neutral,
                summary="We could not fully analyze the ticket automatically.",
                draft_reply="Thank you for reaching out. Our team will review your request and get back to you shortly.",
                needs_human_review=True,
                review_reason="LLM output parsing failed",
                confidence_score=0.0
            )

    # Apply Rules
    result = apply_rules(ticket, result)

    # Processing Time
    end_time = time.time()
    processing_time = round(end_time - start_time, 3)

    logger.info(
        f"[{request_id}] Completed | "
        f"time={processing_time}s | "
        f"fallback={fallback_used} | "
        f"review={result.needs_human_review}"
    )

    return result