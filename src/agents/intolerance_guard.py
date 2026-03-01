"""
IntoleranceGuard — deterministic hard gate, never bypassable.
"""

from src.core.models import Recipe


# ── IntoleranceGuard (deterministico, HARD GATE — mai bypassabile) ───────────

def intolerance_check(recipe: Recipe, intolleranze: list[str]) -> bool:
    """Ritorna True se il piatto è SICURO (nessuna intolleranza violata)."""
    if not intolleranze:
        return True
    recipe_ingredients_lower = {ing.lower() for ing in recipe.ingredients}
    for intol in intolleranze:
        intol_lower = intol.lower().strip()
        if not intol_lower:
            continue
        for ring in recipe_ingredients_lower:
            if intol_lower in ring or ring in intol_lower:
                return False
    return True
