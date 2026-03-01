"""
Orchestrator — core bot class with state, HTTP helpers, recipe selection, bidding, menu.
"""

import json
from typing import Any

import aiohttp
from opentelemetry.trace import Status, StatusCode

from src.core.game_knowledge import TIER_A, TIER_B, TIER_S
from src.utils.monitoring import tracer

from src.core.config import (
    BASE_URL, TEAM_API_KEY, TEAM_ID, MARGIN, QUANTITY_PER_INGREDIENT,
    N_RECIPES, BID_BUDGET_FRACTION, BID_MARKUP, BID_PRICE_MIN, BID_PRICE_MAX,
)
from src.utils.logging_setup import log, log_server_response
from src.core.models import BotState, Recipe
from src.phases import serving, speaking, closed_bid, waiting
from src.agents.scraper import run_scraper_agent, Archetype
from src.utils.price_cache import PriceCacheManager
from src.utils.price_predictor import PricePredictor

from src.api.mcp_tools import get_mcp_tools


class Orchestrator:
    def __init__(self) -> None:
        self.state = BotState()
        self.tools = {tool.__name__: tool for tool in get_mcp_tools(BASE_URL)}
        self.price_cache = PriceCacheManager()
        self.price_predictor = PricePredictor(self.price_cache)

    async def _get_json(self, url: str) -> Any:
        headers = {"x-api-key": TEAM_API_KEY,
                   "Accept": "application/json, text/event-stream"}
        async with aiohttp.ClientSession() as session:
            async with session.get(url, headers=headers) as resp:
                resp.raise_for_status()
                body = await resp.json()
                log_server_response("HTTP", url, resp.status, body)
                return body

    async def fetch_recipes(self) -> list[Recipe]:
        if self.state.recipes:
            log("FETCH",
                f"recipes already cached ({len(self.state.recipes)} items)")
            return self.state.recipes
        log("FETCH", "fetching recipes from server")
        data = await self._get_json(f"{BASE_URL}/recipes")
        recipes = []
        for item in data:
            recipes.append(
                Recipe(
                    name=item["name"],
                    preparation_time_ms=item.get("preparationTimeMs", 0),
                    ingredients=item.get("ingredients", {}),
                    prestige=item.get("prestige", 0),
                )
            )
        self.state.recipes = recipes
        log("FETCH", f"fetched {len(recipes)} recipes")
        return recipes

    async def fetch_restaurant(self) -> dict[str, Any]:
        log("FETCH", f"fetching restaurant data for team {TEAM_ID}")
        data = await self._get_json(f"{BASE_URL}/restaurant/{TEAM_ID}")
        log("FETCH",
            f"balance={data.get('balance')} inventory={list((data.get('inventory') or {}).keys())}")
        return data

    async def fetch_meals(self) -> list[dict[str, Any]]:
        """
        PRIORITÀ 1: Fetch e log di TUTTI gli ordini dei clienti in TUTTI i ristoranti,
        ordinati per restaurant_id e turno corrente.
        """
        with tracer.start_as_current_span("fetch_meals") as span:
            if self.state.current_turn_id is None:
                span.set_status(
                    Status(StatusCode.ERROR, "current_turn_id is None"))
                log("MEALS", "current_turn_id is None, cannot fetch meals")
                return []

            span.set_attribute("turn_id", self.state.current_turn_id)
            span.set_attribute("team_id", TEAM_ID)

            url = f"{BASE_URL}/meals?turn_id={self.state.current_turn_id}&restaurant_id={TEAM_ID}"
            log("MEALS", f"fetching meals from {url}")
            data = await self._get_json(url)

            if not isinstance(data, list):
                span.set_status(
                    Status(StatusCode.ERROR, f"unexpected payload type: {type(data)}"))
                log("MEALS", f"unexpected meals payload type: {type(data)}")
                return []

            # ═══════════════════════════════════════════════════════════════════
            # PRIORITÀ 1: LOG DETTAGLIATO TUTTI GLI ORDINI ORDINATI PER RESTAURANT
            # ═══════════════════════════════════════════════════════════════════

            # Organizza meals per restaurant_id
            meals_by_restaurant: dict[int, list[dict[str, Any]]] = {}
            for meal in data:
                restaurant_id = meal.get("restaurantId")
                if restaurant_id is not None:
                    if restaurant_id not in meals_by_restaurant:
                        meals_by_restaurant[restaurant_id] = []
                    meals_by_restaurant[restaurant_id].append(meal)

            # Log metriche generali
            span.set_attribute("meals.total_count", len(data))
            span.set_attribute("meals.restaurants_count",
                               len(meals_by_restaurant))

            # Log dettagliato PER OGNI RISTORANTE (ordinato per ID)
            for restaurant_id in sorted(meals_by_restaurant.keys()):
                meals = meals_by_restaurant[restaurant_id]
                is_our_restaurant = (restaurant_id == TEAM_ID)

                # Analizza i meals di questo ristorante
                orders_info = []
                total_revenue_potential = 0.0
                executed_count = 0
                pending_count = 0
                cancelled_count = 0

                for meal in meals:
                    order_info = {
                        "meal_id": meal.get("id"),
                        "customer_id": meal.get("customerId"),
                        "customer_name": meal.get("customer", {}).get("name", "unknown"),
                        "dish": meal.get("dish"),
                        "price": meal.get("price", 0),
                        "status": meal.get("status"),
                        "executed": meal.get("executed", False),
                    }
                    orders_info.append(order_info)

                    # Contatori
                    if order_info["executed"]:
                        executed_count += 1
                        total_revenue_potential += order_info["price"]
                    elif order_info["status"] == "cancelled":
                        cancelled_count += 1
                    else:
                        pending_count += 1

                # Log nel tracer per questo ristorante
                prefix = "our_restaurant" if is_our_restaurant else f"competitor.{restaurant_id}"
                span.set_attribute(f"{prefix}.total_orders", len(meals))
                span.set_attribute(f"{prefix}.executed_orders", executed_count)
                span.set_attribute(f"{prefix}.pending_orders", pending_count)
                span.set_attribute(
                    f"{prefix}.cancelled_orders", cancelled_count)
                span.set_attribute(f"{prefix}.revenue",
                                   total_revenue_potential)
                span.set_attribute(
                    f"{prefix}.orders_details", json.dumps(orders_info))

                # Log leggibile
                restaurant_label = "OUR RESTAURANT" if is_our_restaurant else f"COMPETITOR {restaurant_id}"
                log("MEALS",
                    f"[{restaurant_label}] Turn {self.state.current_turn_id}: "
                    f"{len(meals)} orders | "
                    f"Executed: {executed_count} | "
                    f"Pending: {pending_count} | "
                    f"Cancelled: {cancelled_count} | "
                    f"Revenue: €{total_revenue_potential:.2f}")

                # Log dettaglio ogni singolo ordine
                for order in sorted(orders_info, key=lambda x: x["meal_id"] or 0):
                    log("MEALS",
                        f"  [{restaurant_label}] Order #{order['meal_id']}: "
                        f"Customer={order['customer_name']} | "
                        f"Dish={order['dish']} | "
                        f"Price=€{order['price']} | "
                        f"Status={order['status']} | "
                        f"Executed={order['executed']}")

            log("MEALS",
                f"received {len(data)} total meals from {len(meals_by_restaurant)} restaurants")
            return data

    async def fetch_restaurants(self) -> list[dict[str, Any]]:
        """
        PRIORITÀ 2: Fetch e log di TUTTE le informazioni degli altri ristoranti
        (competitors), separate per turno corrente.
        """
        with tracer.start_as_current_span("fetch_restaurants") as span:
            span.set_attribute("team_id", TEAM_ID)
            span.set_attribute("turn_id", self.state.current_turn_id or 0)

            try:
                url = f"{BASE_URL}/restaurants"
                log("FETCH", f"fetching all restaurants info from {url}")
                data = await self._get_json(url)

                if not isinstance(data, list):
                    span.set_status(
                        Status(StatusCode.ERROR, f"unexpected type: {type(data)}"))
                    log("FETCH",
                        f"unexpected restaurants payload type: {type(data)}")
                    return []

                # ═══════════════════════════════════════════════════════════════════
                # PRIORITÀ 2: LOG DETTAGLIATO TUTTI I RISTORANTI SEPARATI PER TURNO
                # ═══════════════════════════════════════════════════════════════════

                our_restaurant = None
                competitors = []

                for restaurant in data:
                    restaurant_id = restaurant.get("id")
                    if restaurant_id == TEAM_ID:
                        our_restaurant = restaurant
                    else:
                        competitors.append(restaurant)

                span.set_attribute("restaurants.total_count", len(data))
                span.set_attribute("competitors.count", len(competitors))

                # Log il nostro ristorante
                if our_restaurant:
                    span.set_attribute(
                        "our_restaurant.balance", our_restaurant.get("balance", 0))
                    span.set_attribute(
                        "our_restaurant.is_open", our_restaurant.get("isOpen", False))
                    inventory = our_restaurant.get("inventory", {}) or {}
                    span.set_attribute(
                        "our_restaurant.inventory_items", len(inventory))
                    span.set_attribute(
                        "our_restaurant.inventory", json.dumps(inventory))

                    log("RESTAURANTS",
                        f"[TURN {self.state.current_turn_id}] OUR RESTAURANT (ID {TEAM_ID}): "
                        f"Balance=€{our_restaurant.get('balance', 0)} | "
                        f"Open={our_restaurant.get('isOpen', False)} | "
                        f"Inventory Items={len(inventory)}")

                # Log ogni competitor separatamente (ordinati per ID)
                for comp in sorted(competitors, key=lambda x: x.get("id", 0)):
                    comp_id = comp.get("id")
                    balance = comp.get("balance", 0)
                    is_open = comp.get("isOpen", False)
                    inventory = comp.get("inventory", {}) or {}
                    menu = comp.get("menu", []) or []

                    # Metriche nel tracer
                    span.set_attribute(
                        f"competitor.{comp_id}.balance", balance)
                    span.set_attribute(
                        f"competitor.{comp_id}.is_open", is_open)
                    span.set_attribute(
                        f"competitor.{comp_id}.inventory_items", len(inventory))
                    span.set_attribute(
                        f"competitor.{comp_id}.inventory", json.dumps(inventory))
                    span.set_attribute(
                        f"competitor.{comp_id}.menu_items", len(menu))
                    span.set_attribute(
                        f"competitor.{comp_id}.menu", json.dumps(menu))

                    # Analisi menu competitor
                    menu_dishes = [item.get("name")
                                   for item in menu if item.get("name")]
                    menu_prices = {item.get("name"): item.get(
                        "price", 0) for item in menu if item.get("name")}
                    avg_price = sum(menu_prices.values()) / \
                        len(menu_prices) if menu_prices else 0

                    span.set_attribute(
                        f"competitor.{comp_id}.dishes", menu_dishes)
                    span.set_attribute(
                        f"competitor.{comp_id}.avg_price", avg_price)

                    # Log dettagliato
                    log("RESTAURANTS",
                        f"[TURN {self.state.current_turn_id}] COMPETITOR {comp_id}: "
                        f"Balance=€{balance} | "
                        f"Open={is_open} | "
                        f"Inventory={len(inventory)} items | "
                        f"Menu={len(menu)} dishes | "
                        f"Avg Price=€{avg_price:.2f}")

                    # Log ogni piatto del competitor
                    for dish_name, price in menu_prices.items():
                        log("RESTAURANTS",
                            f"  [COMPETITOR {comp_id}] Dish: {dish_name} @ €{price}")

                    # Log inventario competitor se rilevante
                    if inventory:
                        inventory_summary = ", ".join(
                            [f"{k}={v}" for k, v in inventory.items()])
                        log("RESTAURANTS",
                            f"  [COMPETITOR {comp_id}] Inventory: {inventory_summary}")

                log("FETCH",
                    f"[TURN {self.state.current_turn_id}] fetched {len(data)} restaurants total: "
                    f"us + {len(competitors)} competitors")
                return data

            except Exception as e:
                span.set_status(Status(StatusCode.ERROR, str(e)))
                log("FETCH", f"failed to fetch restaurants: {e}")
                return []

    async def select_trending_recipes(self, recipes: list[Recipe]) -> list[Recipe]:
        news_data = await run_scraper_agent()

        trending_ingredients = news_data.ingredients
        archetype = news_data.archetype

        # Caso 1: Se ci sono ingredienti di tendenza, filtra le ricette che li contengono
        if trending_ingredients:
            log("TRENDING", f"Ingredienti di tendenza trovati: {trending_ingredients}")
            filtered_recipes = [
                r for r in recipes
                if any(ing.lower() in [i.lower() for i in r.ingredients.keys()] 
                       for ing in trending_ingredients)
            ]
            if filtered_recipes:
                log("TRENDING", f"Trovate {len(filtered_recipes)} ricette con ingredienti di tendenza")
                return filtered_recipes
            log("TRENDING", "Nessuna ricetta trovata con ingredienti di tendenza, fallback su archetipi")

        # Caso 2: Nessun ingrediente, filtra in base all'archetipo
        log("TRENDING", f"Filtraggio per archetipo: {archetype}")

        if archetype == Archetype.ESPLORATORE:
            # Prime 15 ricette ordinate per preparation_time_ms (più veloci)
            sorted_recipes = sorted(recipes, key=lambda r: r.preparation_time_ms)
            return sorted_recipes[:N_RECIPES]

        elif archetype == Archetype.ASTROBARONE:
            # Prime 15 ricette ordinate per preparation_time_ms e prestige
            sorted_recipes = sorted(
                recipes,
                key=lambda r: (r.preparation_time_ms, -r.prestige)
            )
            return sorted_recipes[:N_RECIPES]

        elif archetype == Archetype.SAGGIO:
            # Prime 30 ricette ordinate per prestige (decrescente)
            sorted_recipes = sorted(recipes, key=lambda r: -r.prestige, reverse=True)
            return sorted_recipes[:N_RECIPES]

        elif archetype == Archetype.FAMIGLIA:
            # 15 ricette partendo dalla 100, ordinate per prestige (decrescente)
            sorted_recipes = sorted(recipes, key=lambda r: -r.prestige, reverse=True)
            return sorted_recipes[100:115]

        # Fallback: comportamento originale
        return self.pick_two_simplest_recipes(recipes)

    def pick_two_simplest_recipes(self, recipes: list[Recipe]) -> list[Recipe]:
        return sorted(
            recipes,
            key=lambda r: (
                len(r.ingredients),
                r.preparation_time_ms,
                r.name.lower(),
            ),
        )[:N_RECIPES]

    async def select_tier_recipes(self, recipes: list[Recipe]) -> list[Recipe]:
        """Seleziona ricette tier S/A/B dal pool server, con mix per coprire tutti i clienti."""
        server_by_name: dict[str, Recipe] = {r.name: r for r in recipes}
        selected: list[Recipe] = []
        seen_names: set[str] = set()

        # Priorità: 2 da Tier S, 2 da Tier A, 1 da Tier B
        # TODO: Scommentare appena cambiamo logica del tiering [(TIER_S, 2), (TIER_A, 2), (TIER_B, 1)]
        tier_targets = []
        for tier_list, count in tier_targets:
            added = 0
            for tr in tier_list:
                if added >= count:
                    break
                if tr.name in server_by_name and tr.name not in seen_names:
                    selected.append(server_by_name[tr.name])
                    seen_names.add(tr.name)
                    added += 1

        if not selected:
            log("TIER", "no tier recipes found on server, falling back to simplest")
            return await self.select_trending_recipes(recipes)

        log("TIER",
            f"selected {len(selected)} tier recipes: {[r.name for r in selected]}")
        return selected

    def plan_bids(self, balance: float, recipes: list[Recipe]) -> list[dict[str, Any]]:
        unique_ingredients = sorted(set(
            ing for r in recipes for ing in r.ingredients))
        if not unique_ingredients:
            return []

        quantity = QUANTITY_PER_INGREDIENT
        bids = []
        self.state.ingredient_bid_price = {}

        for name in unique_ingredients:
            predicted_price = self.price_predictor.predict(name)
            # Add markup to beat competitors, then clamp to [min, max]
            bid_price = min(BID_PRICE_MAX, max(BID_PRICE_MIN,
                            round(predicted_price * BID_MARKUP, 2)))
            self.state.ingredient_bid_price[name] = bid_price
            bids.append(
                {"ingredient": name, "bid": int(round(bid_price, 0)), "quantity": quantity})

        # Scale down if total exceeds budget
        budget = balance * BID_BUDGET_FRACTION
        total_cost = sum(b["bid"] * b["quantity"] for b in bids)
        if total_cost > budget and total_cost > 0:
            scale = budget / total_cost
            for b in bids:
                b["bid"] = min(BID_PRICE_MAX, max(BID_PRICE_MIN,
                               round(b["bid"] * scale)))
                self.state.ingredient_bid_price[b["ingredient"]] = b["bid"]

        log("BID",
            f"budget={budget:.2f} ingredients={len(unique_ingredients)} "
            f"total_cost={sum(b['bid'] * b['quantity'] for b in bids):.2f}")
        log("BID", f"bids planned: {bids}")
        return bids

    def build_menu(self, recipes: list[Recipe]) -> list[dict[str, Any]]:
        items: list[dict[str, Any]] = []
        self.state.menu_prices = {}
        for recipe in recipes:
            cost = 0.0
            for ingredient in recipe.ingredients:
                cost += self.state.ingredient_bid_price.get(ingredient, 1.0)
            price = int(round(max(1.0, cost * MARGIN)))
            self.state.menu_prices[recipe.name] = price
            items.append({"name": recipe.name, "price": price})
            log("MENU",
                f"recipe={recipe.name} cost={cost:.2f} price={price:.2f}")
        return items

    def can_cook(self, recipe: Recipe) -> bool:
        for ingredient, qty in recipe.ingredients.items():
            if self.state.inventory.get(ingredient, 0) < qty:
                return False
        return True

    async def _resolve_client_id_from_meals(self, client_name: str) -> str:
        meals = await self.fetch_meals()
        normalized_client_name = client_name.lower().strip()
        for meal in meals:
            customer = meal.get("customer") or {}
            meal_customer_name = str(customer.get("name", "")).lower().strip()
            if normalized_client_name and meal_customer_name == normalized_client_name:
                customer_id = meal.get("customerId")
                if customer_id is not None:
                    return str(customer_id)
                meal_id = meal.get("id")
                if meal_id is not None:
                    return str(meal_id)
        return ""

    # ── Phase delegation ─────────────────────────────────────────────────────

    async def speaking_phase(self) -> None:
        await speaking.speaking_phase(self)

    async def closed_bid_phase(self) -> None:
        await closed_bid.closed_bid_phase(self)

    async def waiting_phase(self) -> None:
        await waiting.waiting_phase(self)

    async def serving_phase(self) -> None:
        await serving.serving_phase(self)

    async def handle_client(self, data: dict[str, Any]) -> None:
        await serving.handle_client(self, data)

    async def handle_preparation_complete(self, data: dict[str, Any]) -> None:
        await serving.handle_preparation_complete(self, data)
