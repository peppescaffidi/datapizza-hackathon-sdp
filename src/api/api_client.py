"""Thin async wrappers around the game server HTTP + MCP endpoints."""

import aiohttp
from src.core.config import TEAM_ID, TEAM_API_KEY, BASE_URL

_HEADERS = {"x-api-key": TEAM_API_KEY, "Content-Type": "application/json"}


# ─── HTTP GET helpers ───────────────────────────────────────────────

async def _get(path: str, params: dict | None = None) -> dict | list:
    async with aiohttp.ClientSession() as s:
        async with s.get(f"{BASE_URL}{path}", headers=_HEADERS, params=params) as r:
            r.raise_for_status()
            return await r.json()


async def get_recipes() -> list[dict]:
    return await _get("/recipes")


async def get_restaurant() -> dict:
    return await _get(f"/restaurant/{TEAM_ID}")


async def get_restaurants() -> list[dict]:
    return await _get("/restaurants")


async def get_menu() -> list[dict]:
    return await _get(f"/restaurant/{TEAM_ID}/menu")


async def get_market_entries() -> list[dict]:
    return await _get("/market/entries")


async def get_bid_history(turn_id: int) -> list[dict]:
    return await _get("/bid_history", {"turn_id": turn_id})


async def get_meals(turn_id: int) -> list[dict]:
    return await _get("/meals", {"turn_id": turn_id, "restaurant_id": TEAM_ID})


# ─── MCP tool calls ────────────────────────────────────────────────

async def _mcp(tool_name: str, arguments: dict) -> dict:
    payload = {
        "jsonrpc": "2.0",
        "method": "tools/call",
        "id": 1,
        "params": {"name": tool_name, "arguments": arguments},
    }
    async with aiohttp.ClientSession() as s:
        async with s.post(f"{BASE_URL}/mcp", json=payload, headers=_HEADERS) as r:
            r.raise_for_status()
            data = await r.json()
            result = data.get("result", {})
            if result.get("isError"):
                raise RuntimeError(result["content"][0]["text"])
            return result


async def save_menu(items: list[dict]) -> dict:
    """items: [{name: str, price: number}, ...]"""
    return await _mcp("save_menu", {"items": items})


async def closed_bid(bids: list[dict]) -> dict:
    """bids: [{ingredient: str, bid: number, quantity: number}, ...]"""
    return await _mcp("closed_bid", {"bids": bids})


async def prepare_dish(dish_name: str) -> dict:
    return await _mcp("prepare_dish", {"dish_name": dish_name})


async def serve_dish(dish_name: str, client_id: str) -> dict:
    return await _mcp("serve_dish", {"dish_name": dish_name, "client_id": client_id})


async def set_open(is_open: bool) -> dict:
    return await _mcp("update_restaurant_is_open", {"is_open": is_open})


async def create_market_entry(side: str, ingredient_name: str, quantity: int, price: float) -> dict:
    return await _mcp("create_market_entry", {
        "side": side, "ingredient_name": ingredient_name,
        "quantity": quantity, "price": price,
    })


async def execute_transaction(market_entry_id: int) -> dict:
    return await _mcp("execute_transaction", {"market_entry_id": market_entry_id})


async def delete_market_entry(market_entry_id: int) -> dict:
    return await _mcp("delete_market_entry", {"market_entry_id": market_entry_id})


async def send_message(recipient_id: int, text: str) -> dict:
    return await _mcp("send_message", {"recipient_id": recipient_id, "text": text})
