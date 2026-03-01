"""
Serving phase — handle client orders and dish preparation/delivery.
"""

from __future__ import annotations

from typing import TYPE_CHECKING, Any

from src.agents.client_parser import parse_client_order
from src.agents.dish_matcher import choose_cookable_dish
from src.agents.intolerance_guard import intolerance_check
from src.utils.logging_setup import log, log_sales
from src.utils.monitoring import tracer
from opentelemetry.trace import Status, StatusCode

if TYPE_CHECKING:
    from src.core.orchestrator import Orchestrator


async def serving_phase(bot: Orchestrator) -> None:
    log("PHASE", "serving started")


async def handle_client(bot: Orchestrator, data: dict[str, Any]) -> None:
    from src.core.config import TEAM_ID
    
    with tracer.start_as_current_span("handle_client") as span:
        client_name = str(data.get("clientName") or "")
        order_text = str(data.get("orderText") or "").lower()
        parsed_order = await parse_client_order(order_text)
        intolleranze = parsed_order.get("intolleranze", [])
        if not isinstance(intolleranze, list):
            intolleranze = []
        client_id = await bot._resolve_client_id_from_meals(client_name)
        if not client_id:
            client_id = str(data.get("clientId")
                            or data.get("client_id") or "")

        span.set_attribute("client.id", client_id)
        span.set_attribute("client.name", client_name)
        span.set_attribute("client.order_text", order_text)
        span.set_attribute("client.intolerances", intolleranze)
        span.set_attribute("team_id", TEAM_ID)
        span.set_attribute("turn_id", bot.state.current_turn_id or 0)
        
        log("SERVE",
            f"client_spawned id={client_id} order='{order_text}' raw={data}")
        log_sales(
            f"--- NEW CLIENT --- ID: {client_id} | Order Text: '{order_text}'")

        if not client_id:
            span.set_attribute("client.satisfied", False)
            span.set_attribute("client.rejection_reason", "missing_client_id")
            span.set_status(Status(StatusCode.ERROR, "missing client id"))
            log("SERVE", "missing client id, skipping")
            log_sales(f"FAILED: Client ID missing from event data: {data}")
            return

        async with bot.state.inventory_lock:
            cookable = [
                r for r in bot.state.selected_recipes if bot.can_cook(r)]
            cookable = [
                r for r in cookable if intolerance_check(r, intolleranze)]
            
            span.set_attribute("cookable_recipes", [r.name for r in cookable])
            
            if not cookable:
                span.set_attribute("client.satisfied", False)
                span.set_attribute("client.rejection_reason", "no_cookable_recipes")
                span.set_status(Status(StatusCode.ERROR, "no cookable recipes"))
                log("SERVE",
                    f"no cookable recipes available, inventory={bot.state.inventory}")
                log_sales(
                    f"FAILED: Cannot cook ANY recipe for {client_id}. Current Inventory: {bot.state.inventory}")
                return

            requested = None
            log_sales(
                f"Available cookable recipes: {[r.name for r in cookable]}")
            for recipe in cookable:
                if recipe.name.lower() in order_text:
                    requested = recipe
                    log_sales(
                        f"MATCH FOUND: Order '{order_text}' matches cookable recipe '{recipe.name}'")
                    break
            if not requested:
                llm_chosen_name = await choose_cookable_dish(order_text, cookable)
                chosen = next(
                    (r for r in cookable if r.name == llm_chosen_name),
                    None,
                )
                if chosen:
                    span.set_attribute("client.exact_match", False)
                    span.set_attribute("client.llm_matched", True)
                    log_sales(
                        f"NO EXACT MATCH: LLM selected '{chosen.name}' for order '{order_text}' among cookable recipes")
                else:
                    chosen = cookable[0]
                    span.set_attribute("client.exact_match", False)
                    span.set_attribute("client.llm_matched", False)
                    log_sales(
                        f"NO EXACT MATCH: Order '{order_text}' didn't match any cookable recipe name exactly. LLM gave no valid choice, fallback to first available: '{chosen.name}'")
            else:
                chosen = requested
                span.set_attribute("client.exact_match", True)

            span.set_attribute("client.dish_prepared", chosen.name)
            span.set_attribute("client.dish_price", bot.state.menu_prices.get(chosen.name, 0))
            
            log("SERVE",
                f"chosen dish={chosen.name} (requested={'yes' if requested else 'no, fallback'})")

            for ingredient, qty in chosen.ingredients.items():
                bot.state.inventory[ingredient] = bot.state.inventory.get(
                    ingredient, 0) - qty
            log("SERVE", f"inventory after deduction: {bot.state.inventory}")

        log("SERVE", f"calling prepare_dish for {chosen.name}")
        log_sales(
            f"PREPARING: Calling server tool 'prepare_dish' for '{chosen.name}' (Client {client_id})")
        await bot.tools["prepare_dish"](chosen.name)
        bot.state.pending_serves.setdefault(chosen.name, []).append(client_id)
        log("SERVE", f"preparing {chosen.name} for client {client_id}")


async def handle_preparation_complete(bot: Orchestrator, data: dict[str, Any]) -> None:
    from src.core.config import TEAM_ID
    
    with tracer.start_as_current_span("handle_preparation_complete") as span:
        dish_name = data.get("dish", "")
        span.set_attribute("dish.name", dish_name)
        span.set_attribute("team_id", TEAM_ID)
        span.set_attribute("turn_id", bot.state.current_turn_id or 0)
        
        log("SERVE",
            f"preparation_complete event: dish={dish_name} raw={data}")
        log_sales(
            f"--- DISH READY --- Server said '{dish_name}' is ready. Raw: {data}")

        if not dish_name:
            span.set_status(Status(StatusCode.ERROR, "empty dish name"))
            log("SERVE", "preparation_complete: empty dish name, skipping")
            log_sales(
                "FAILED: Server sent preparation_complete but 'orderText' (dish name) is empty.")
            return
        
        queue = bot.state.pending_serves.get(dish_name, [])
        if not queue:
            span.set_status(Status(StatusCode.ERROR, "no pending client"))
            log("SERVE", f"dish ready with no pending client: {dish_name}")
            log_sales(
                f"FAILED: Server said '{dish_name}' is ready, but we have NO PENDING CLIENTS waiting for this dish. (Pending queues: {bot.state.pending_serves})")
            return
        
        client_id = queue.pop(0)
        span.set_attribute("client.id", client_id)
        
        log("SERVE", f"calling serve_dish dish={dish_name} client={client_id}")
        log_sales(
            f"SERVING: Calling server tool 'serve_dish' for '{dish_name}' to Client {client_id}")
        
        await bot.tools["serve_dish"](dish_name, client_id)
        
        # Cliente SODDISFATTO
        span.set_attribute("client.satisfied", True)
        span.set_attribute("dish.served", dish_name)
        span.set_attribute("dish.price", bot.state.menu_prices.get(dish_name, 0))
        
        log("SERVE", f"served {dish_name} to client {client_id}")
        log_sales(f"SUCCESS: Dish '{dish_name}' served to {client_id}")
