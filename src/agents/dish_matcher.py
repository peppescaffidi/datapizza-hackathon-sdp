"""
DishMatcher agent — LLM-based dish selection + deterministic matching by client type.
"""

import asyncio

from src.core.config import llm_client
from src.utils.logging_setup import log
from src.core.models import DishChoice, Recipe


DISH_SELECTOR_PROMPT = """You are a dish matcher for a restaurant.
Given the client order text and a list of cookable candidate dishes (with their ingredients), choose the best matching dish.

Rules:
- You MUST choose only from the provided candidates.
- Prefer semantic match (ingredients, style, intent), not only exact keyword overlap.
- If the client asks for a specific INGREDIENT (e.g., "voglio qualcosa con Carne di Drago"), find a dish that contains that ingredient.
- If the client asks for a specific DISH NAME, match the dish name.
- If the order does not clearly match any candidate, return null.
"""


async def choose_cookable_dish(
    order_text: str,
    cookable_recipes: list[Recipe],
) -> str | None:
    """Choose one dish among cookable candidates via LLM structured output.
    
    Now accepts full Recipe objects to allow ingredient-based matching.
    """
    if not cookable_recipes:
        return None
    
    candidates_text = "\n".join(
        f"- {r.name} (ingredients: {', '.join(r.ingredients.keys())})"
        for r in cookable_recipes
    )
    cookable_names = [r.name for r in cookable_recipes]
    try:
        response = await asyncio.wait_for(
            llm_client.a_structured_response(
                input=(
                    f"Client order:\n\"{order_text}\"\n\n"
                    f"Cookable candidates:\n{candidates_text}"
                ),
                output_cls=DishChoice,
                system_prompt=DISH_SELECTOR_PROMPT,
            ),
            timeout=3.0,
        )
        parsed: DishChoice = response.structured_data[0]
        selected = (parsed.chosen_dish or "").strip()
        if not selected:
            return None
        selected_lower = selected.lower()
        for name in cookable_names:
            if name.lower() == selected_lower:
                return name
        log("MATCHER",
            f"LLM selected non-candidate dish '{selected}', fallback")
        return None
    except Exception as exc:
        log("MATCHER", f"LLM dish selection failed ({exc}), fallback")
        return None
