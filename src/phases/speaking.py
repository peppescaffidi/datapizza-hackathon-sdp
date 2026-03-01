"""
Speaking phase — fetch recipes, select tiers, plan bids, save menu.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

from src.utils.logging_setup import log
from src.utils.monitoring import tracer

if TYPE_CHECKING:
    from src.core.orchestrator import Orchestrator
    from src.core.config import TEAM_ID


async def speaking_phase(bot: Orchestrator) -> None:
    from src.core.config import TEAM_ID
    
    with tracer.start_as_current_span("speaking_phase") as span:
        span.set_attribute("team_id", TEAM_ID)
        span.set_attribute("turn_id", bot.state.current_turn_id or 0)
        
        recipes = await bot.fetch_recipes()
        restaurant = await bot.fetch_restaurant()
        balance = float(restaurant.get("balance", 0))
        
        span.set_attribute("budget.initial", balance)
        
        bot.state.selected_recipes = await bot.select_tier_recipes(recipes)
        span.set_attribute("selected_recipes", [r.name for r in bot.state.selected_recipes])

        log("PLAN",
            f"selected recipes: {[r.name for r in bot.state.selected_recipes]}")
        log("PLAN", f"balance={balance}")

        bids = bot.plan_bids(balance, bot.state.selected_recipes)
        span.set_attribute("bids.count", len(bids))
        span.set_attribute("bids.total_amount", sum(b["bid"] * b["quantity"] for b in bids))
        
        menu = bot.build_menu(bot.state.selected_recipes)
        span.set_attribute("menu.items_count", len(menu))

        log("PLAN", f"calling save_menu with {len(menu)} items: {menu}")
        await bot.tools["save_menu"](menu)
        log("PLAN", "save_menu completed")
