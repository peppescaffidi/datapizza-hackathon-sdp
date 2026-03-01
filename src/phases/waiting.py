"""
Waiting phase — refresh inventory, update menu, open/close restaurant.
"""

from __future__ import annotations

import json
from typing import TYPE_CHECKING

from src.utils.logging_setup import log
from src.utils.monitoring import tracer
from opentelemetry.trace import Status, StatusCode

if TYPE_CHECKING:
    from src.core.orchestrator import Orchestrator


async def waiting_phase(bot: Orchestrator) -> None:
    from src.core.config import TEAM_ID
    
    with tracer.start_as_current_span("waiting_phase") as span:
        span.set_attribute("team_id", TEAM_ID)
        span.set_attribute("turn_id", bot.state.current_turn_id or 0)
        
        restaurant = await bot.fetch_restaurant()
        inventory = restaurant.get("inventory", {}) or {}
        bot.state.inventory = {k: int(v) for k, v in inventory.items()}
        
        # Log auction results
        span.set_attribute("auction.inventory_received", json.dumps(bot.state.inventory))
        span.set_attribute("auction.items_bought", len(bot.state.inventory))
        total_items = sum(bot.state.inventory.values())
        span.set_attribute("auction.total_quantity", total_items)
        
        log("WAIT", f"inventory after auction: {bot.state.inventory}")

        # PRIORITÀ 2: Fetch info di tutti i ristoranti (competitors)
        await bot.fetch_restaurants()
        
        # PRIORITÀ 1: Fetch tutti gli ordini attivi
        await bot.fetch_meals()

        cookable = [r for r in bot.state.selected_recipes if bot.can_cook(r)]
        not_cookable = [
            r.name for r in bot.state.selected_recipes if not bot.can_cook(r)]
        
        span.set_attribute("recipes.cookable", [r.name for r in cookable])
        span.set_attribute("recipes.not_cookable", not_cookable)
        
        log("WAIT", f"cookable: {[r.name for r in cookable]}")
        if not_cookable:
            log("WAIT", f"NOT cookable (missing ingredients): {not_cookable}")
        menu = bot.build_menu(cookable)

        if menu:
            span.set_attribute("restaurant.is_open", True)
            span.set_attribute("menu.items_count", len(menu))
            log("WAIT", f"calling save_menu with {len(menu)} items")
            await bot.tools["save_menu"](menu)
            await bot.tools["update_restaurant_is_open"](True)
            log("MENU", f"menu saved with {len(menu)} items, restaurant open")
        else:
            span.set_attribute("restaurant.is_open", False)
            span.set_status(Status(StatusCode.ERROR, "no cookable items"))
            log("WAIT", "no cookable items, closing restaurant")
            await bot.tools["update_restaurant_is_open"](False)
            log("MENU", "no cookable items, restaurant closed")
