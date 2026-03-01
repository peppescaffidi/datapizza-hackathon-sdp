"""
Game state manager — single source of truth for the current turn.
Short-term state resets each turn; long-term memory persists.
"""

from __future__ import annotations
import asyncio
import api_client


class GameState:
    def __init__(self):
        # Turn info
        self.turn_id: int = 0
        self.phase: str = "stopped"

        # Restaurant snapshot (refreshed from server)
        self.balance: float = 1000
        self.reputation: float = 100
        self.inventory: dict[str, int] = {}
        self.menu: list[dict] = []
        self.is_open: bool = False

        # Serving phase tracking
        self.reserved_ingredients: dict[str, int] = {}  # ingredients claimed by in-flight dishes
        self.dishes_in_preparation: dict[str, asyncio.Future] = {}
        self.inventory_lock = asyncio.Lock()

        # Long-term memory (persists across turns)
        self.bid_history: dict[str, list[float]] = {}  # ingredient -> list of winning prices
        self.turn_results: list[dict] = []  # summary per turn
        self.clients_served: int = 0
        self.clients_missed: int = 0
        
        # Current turn bid prices (set during closed_bid, used for menu pricing)
        self.ingredient_bid_prices: dict[str, float] = {}

    def set_phase(self, phase: str):
        self.phase = phase

    async def refresh(self):
        """Pull latest restaurant state from server."""
        data = await api_client.get_restaurant()
        self.balance = data.get("balance", self.balance)
        self.reputation = data.get("reputation", self.reputation)
        self.inventory = {}
        for item in data.get("inventory", []):
            name = item.get("name", item.get("ingredient", ""))
            qty = item.get("quantity", 1)
            self.inventory[name] = self.inventory.get(name, 0) + qty
        self.menu = data.get("menu", [])
        self.is_open = data.get("isOpen", False)

    def available_inventory(self) -> dict[str, int]:
        """Inventory minus reserved ingredients."""
        result = dict(self.inventory)
        for ing, qty in self.reserved_ingredients.items():
            result[ing] = result.get(ing, 0) - qty
            if result[ing] <= 0:
                del result[ing]
        return result

    async def reserve_ingredients(self, ingredients: set[str]) -> bool:
        """Try to reserve ingredients for a dish. Returns True if successful."""
        async with self.inventory_lock:
            avail = self.available_inventory()
            if not all(avail.get(ing, 0) >= 1 for ing in ingredients):
                return False
            for ing in ingredients:
                self.reserved_ingredients[ing] = self.reserved_ingredients.get(ing, 0) + 1
            return True

    def release_ingredients(self, ingredients: set[str]):
        """Release reserved ingredients (e.g. if prepare fails)."""
        for ing in ingredients:
            self.reserved_ingredients[ing] = max(0, self.reserved_ingredients.get(ing, 0) - 1)

    def consume_ingredients(self, ingredients: set[str]):
        """Mark ingredients as consumed (after successful serve)."""
        for ing in ingredients:
            self.inventory[ing] = max(0, self.inventory.get(ing, 0) - 1)
            self.reserved_ingredients[ing] = max(0, self.reserved_ingredients.get(ing, 0) - 1)

    def reset_turn(self):
        """Reset short-term state for new turn."""
        self.reserved_ingredients.clear()
        self.dishes_in_preparation.clear()
        self.clients_served = 0
        self.clients_missed = 0


# Singleton
game_state = GameState()
