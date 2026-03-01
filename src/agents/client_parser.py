"""
ClientParser agent — LLM-based order parsing with deterministic fallback.
"""

import asyncio
import re
from typing import Any

from src.core.game_knowledge import CLIENT_TYPE_KEYWORDS

from src.core.config import llm_client
from src.utils.logging_setup import log
from src.core.models import ClientOrder


CLIENT_PARSER_PROMPT = """You are an order parser for a restaurant in a gastronomic multiverse.
Given the text of a client's order, extract structured information.

Client types:
- "esploratore": Galactic Explorer — in a hurry, low budget, low quality
- "astrobarone": Astrobaron — very little time, high budget, high quality
- "saggio": Cosmic Sage — lots of time, high budget, highest quality
- "famiglia": Orbital Family — lots of time, mixed budget, balanced quality

IMPORTANT: Intolerances are CRITICAL. If the client mentions ANY allergy, intolerance,
sensitivity or aversion to an ingredient, you MUST include it in the intolerances list.
Look for keywords like: "allergico", "intollerante", "non posso mangiare", "senza", "evitare", "no [ingredient]"."""


def parse_client_order_fallback(order_text: str) -> dict[str, Any]:
    """Deterministic fallback if LLM fails or is too slow."""
    order_lower = order_text.lower()
    tipo = "unknown"
    for client_type, keywords in CLIENT_TYPE_KEYWORDS.items():
        if any(kw in order_lower for kw in keywords):
            tipo = client_type
            break

    intolleranze: list[str] = []
    intolerance_patterns = [
        r"allergic[oa]?\s+(?:to\s+)?(.+?)(?:\.|,|!|\?|$)",
        r"intoleran(?:t|ce)\s+(?:to\s+)?(.+?)(?:\.|,|!|\?|$)",
        r"(?:without|no|avoid|cannot\s+eat)\s+(.+?)(?:\.|,|!|\?|$)",
        r"allergic[oa]?\s+(?:a|al|alla|alle|ai|agli)\s+(.+?)(?:\.|,|!|\?|$)",
        r"intollerante?\s+(?:a|al|alla|alle|ai|agli)\s+(.+?)(?:\.|,|!|\?|$)",
        r"(?:senza|evitare?|non.*?mangiare?)\s+(.+?)(?:\.|,|!|\?|$)",
    ]
    for pattern in intolerance_patterns:
        matches = re.findall(pattern, order_lower)
        intolleranze.extend(m.strip() for m in matches)

    return {
        "tipo_cliente": tipo,
        "piatto_richiesto": None,
        "intolleranze": intolleranze,
        "budget_hint": "unknown",
        "urgency": "unknown",
    }


async def parse_client_order(order_text: str) -> dict[str, Any]:
    """Parse orderText with LLM structured output, deterministic fallback on error/timeout."""
    try:
        response = await asyncio.wait_for(
            llm_client.a_structured_response(
                input=f"Client order:\n\"{order_text}\"",
                output_cls=ClientOrder,
                system_prompt=CLIENT_PARSER_PROMPT,
            ),
            timeout=5.0,
        )
        parsed: ClientOrder = response.structured_data[0]
        result = parsed.model_dump()
        log("PARSER", f"LLM parsed: {result}")
        return result
    except Exception as exc:
        log("PARSER", f"LLM parse failed ({exc}), using fallback")
        return parse_client_order_fallback(order_text)
