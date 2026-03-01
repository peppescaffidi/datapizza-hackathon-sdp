"""
Tool MCP per interagire con il server di gioco via JSON-RPC.
Ogni tool corrisponde a un'operazione documentata nella specifica.
"""
import json

import aiohttp
from datapizza.tools import tool

from src.core.config import TEAM_API_KEY
from src.utils.logging_setup import log


def get_mcp_tools(base_url: str):
    """Restituisce la lista di tool configurati con base_url e api_key."""
    api_key = TEAM_API_KEY
    headers = {
        "x-api-key": api_key,
        "Content-Type": "application/json",
        "Accept": "application/json, text/event-stream",
    }

    async def _call_mcp(tool_name: str, tool_input: dict) -> str:
        payload = {
            "jsonrpc": "2.0",
            "method": "tools/call",
            "id": 1,
            "params": {"name": tool_name, "arguments": tool_input},
        }
        async with aiohttp.ClientSession() as session:
            async with session.post(f"{base_url}/mcp", json=payload, headers=headers) as resp:
                raw_text = await resp.text()
                try:
                    data = json.loads(raw_text)
                except json.JSONDecodeError:
                    log("MCP", f"ERRORE: risposta non JSON ({resp.status}) -> {raw_text[:200]}")
                    return f"ERRORE: risposta non JSON ({resp.status}) -> {raw_text}"

                result = data.get("result", {})
                if result.get("isError"):
                    content = result.get("content", [{}])
                    error_msg = content[0].get("text", str(result))
                    log("MCP", f"ERRORE {tool_name}: {error_msg}")
                    return f"ERRORE: {error_msg}"
                content = result.get("content", [{}])
                response_text = content[0].get("text", str(result))
                log("MCP", f"{tool_name} OK: {response_text[:200]}")
                return response_text

    # ---- Definizione tool ----

    @tool(description="Invia offerte nell'asta cieca per acquistare ingredienti")
    async def closed_bid(bids: list) -> str:
        """bids: lista di {ingredient, bid, quantity}"""
        return await _call_mcp("closed_bid", {"bids": bids})

    @tool(description="Imposta o aggiorna il menu del ristorante")
    async def save_menu(items: list) -> str:
        """items: lista di {name, price}"""
        return await _call_mcp("save_menu", {"items": items})

    @tool(description="Avvia la preparazione di un piatto")
    async def prepare_dish(dish_name: str) -> str:
        return await _call_mcp("prepare_dish", {"dish_name": dish_name})

    @tool(description="Servi un piatto a un cliente")
    async def serve_dish(dish_name: str, client_id: str) -> str:
        return await _call_mcp("serve_dish", {"dish_name": dish_name, "client_id": client_id})

    @tool(description="Apri o chiudi il ristorante")
    async def update_restaurant_is_open(is_open: bool) -> str:
        return await _call_mcp("update_restaurant_is_open", {"is_open": is_open})

    @tool(description="Crea un'offerta di acquisto o vendita nel mercato")
    async def create_market_entry(side: str, ingredient_name: str, quantity: int, price: float) -> str:
        """side: BUY o SELL"""
        return await _call_mcp("create_market_entry", {
            "side": side,
            "ingredient_name": ingredient_name,
            "quantity": quantity,
            "price": price,
        })

    @tool(description="Accetta un'entry di mercato esistente")
    async def execute_transaction(market_entry_id: int) -> str:
        return await _call_mcp("execute_transaction", {"market_entry_id": market_entry_id})

    @tool(description="Rimuovi una tua entry di mercato")
    async def delete_market_entry(market_entry_id: int) -> str:
        return await _call_mcp("delete_market_entry", {"market_entry_id": market_entry_id})

    @tool(description="Invia un messaggio diretto a un altro ristorante")
    async def send_message(recipient_id: int, text: str) -> str:
        return await _call_mcp("send_message", {"recipient_id": recipient_id, "text": text})

    # ---- Tool di lettura dati (HTTP GET) ----

    @tool(description="Ottieni info sul tuo ristorante: saldo, inventario, reputazione")
    async def get_restaurant_info(restaurant_id: int) -> str:
        async with aiohttp.ClientSession() as session:
            async with session.get(
                f"{base_url}/restaurant/{restaurant_id}",
                headers={
                    "x-api-key": api_key,
                    "Accept": "application/json, text/event-stream",
                },
            ) as resp:
                return await resp.text()

    @tool(description="Ottieni le ricette disponibili con ingredienti e tempi")
    async def get_recipes() -> str:
        async with aiohttp.ClientSession() as session:
            async with session.get(
                f"{base_url}/recipes",
                headers={
                    "x-api-key": api_key,
                    "Accept": "application/json, text/event-stream",
                },
            ) as resp:
                return await resp.text()

    @tool(description="Ottieni le entry attive nel mercato")
    async def get_market_entries() -> str:
        async with aiohttp.ClientSession() as session:
            async with session.get(
                f"{base_url}/market/entries",
                headers={
                    "x-api-key": api_key,
                    "Accept": "application/json, text/event-stream",
                },
            ) as resp:
                return await resp.text()

    return [
        closed_bid,
        save_menu,
        prepare_dish,
        serve_dish,
        update_restaurant_is_open,
        create_market_entry,
        execute_transaction,
        delete_market_entry,
        send_message,
        get_restaurant_info,
        get_recipes,
        get_market_entries,
    ]