"""
Closed bid phase — submit ingredient bids.
"""

from __future__ import annotations

import json
from typing import TYPE_CHECKING

from src.utils.logging_setup import log
from src.utils.monitoring import tracer
from opentelemetry.trace import Status, StatusCode

if TYPE_CHECKING:
    from src.core.orchestrator import Orchestrator


async def closed_bid_phase(bot: Orchestrator) -> None:
    from src.core.config import TEAM_ID
    
    with tracer.start_as_current_span("closed_bid_phase") as span:
        span.set_attribute("team_id", TEAM_ID)
        span.set_attribute("turn_id", bot.state.current_turn_id or 0)
        
        if not bot.state.selected_recipes:
            log("BID", "no selected recipes in state, re-fetching")
            recipes = await bot.fetch_recipes()
            bot.state.selected_recipes = await bot.select_tier_recipes(recipes)

        restaurant = await bot.fetch_restaurant()
        balance = float(restaurant.get("balance", 0))
        span.set_attribute("balance.before_bids", balance)
        
        bids = bot.plan_bids(balance, bot.state.selected_recipes)
        
        if bids:
            span.set_attribute("bids.count", len(bids))
            span.set_attribute("bids.ingredients", [b["ingredient"] for b in bids])
            span.set_attribute("bids.details", json.dumps(bids))
            total_bid_cost = sum(b["bid"] * b["quantity"] for b in bids)
            span.set_attribute("bids.total_cost", total_bid_cost)
            
            log("BID", f"calling closed_bid with {len(bids)} bids")
            await bot.tools["closed_bid"](bids)
            log("BID", f"submitted {len(bids)} bids")
        else:
            span.set_attribute("bids.count", 0)
            span.set_status(Status(StatusCode.ERROR, "no bids to submit"))
            log("BID", "no bids to submit")
