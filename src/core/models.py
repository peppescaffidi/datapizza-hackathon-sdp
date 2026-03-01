"""
Data models — Pydantic structured output models + dataclasses for state.
"""

import asyncio
from dataclasses import dataclass, field
from typing import Literal

from pydantic import BaseModel, Field


# ── Pydantic structured output model for client order parsing ─────────────────

class ClientOrder(BaseModel):
    tipo_cliente: Literal["esploratore", "astrobarone", "saggio", "famiglia", "unknown"] = Field(
        description="Client type: esploratore (Galactic Explorer, in a hurry, low budget), "
                    "astrobarone (Astrobaron, very little time, high budget, high quality), "
                    "saggio (Cosmic Sage, lots of time, high budget, highest quality), "
                    "famiglia (Orbital Family, lots of time, mixed budget, balanced quality), "
                    "unknown if unclear",
    )
    piatto_richiesto: str | None = Field(
        default=None,
        description="Name of the dish if explicitly mentioned by the client, otherwise null",
    )
    intolleranze: list[str] = Field(
        default_factory=list,
        description="List of ingredients the client is intolerant/allergic to. "
                    "CRITICAL: include ANY allergy, intolerance, sensitivity, or aversion "
                    "mentioned by the client. Look for keywords like: allergic, intolerant, "
                    "cannot eat, without, avoid, no [ingredient].",
    )
    budget_hint: Literal["alto", "medio", "basso", "unknown"] = Field(
        default="unknown",
        description="Budget hint: alto (high), medio (medium), basso (low), unknown",
    )
    urgency: Literal["alta", "media", "bassa", "unknown"] = Field(
        default="unknown",
        description="Urgency: alta (high), media (medium), bassa (low), unknown",
    )


class DishChoice(BaseModel):
    chosen_dish: str | None = Field(
        default=None,
        description="Exact dish name chosen from the provided cookable candidates, or null if no good match.",
    )


@dataclass
class Recipe:
    name: str
    preparation_time_ms: int
    ingredients: dict[str, int]
    prestige: int


@dataclass
class BotState:
    recipes: list[Recipe] = field(default_factory=list)
    selected_recipes: list[Recipe] = field(default_factory=list)
    ingredient_bid_price: dict[str, float] = field(default_factory=dict)
    menu_prices: dict[str, float] = field(default_factory=dict)
    inventory: dict[str, int] = field(default_factory=dict)
    pending_serves: dict[str, list[str]] = field(default_factory=dict)
    inventory_lock: asyncio.Lock = field(default_factory=asyncio.Lock)
    current_turn_id: int | None = None
