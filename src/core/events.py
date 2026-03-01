"""
SSE event handling — dispatch, handlers, connection lifecycle.
"""

import json
from typing import Any, Awaitable, Callable

import aiohttp

from src.core.config import BASE_URL, TEAM_API_KEY, TEAM_ID
from src.utils.logging_setup import log, SESSION_ID
from src.core.orchestrator import Orchestrator
from src.utils.monitoring import tracer


bot = Orchestrator()


async def game_started(data: dict[str, Any]) -> None:
    with tracer.start_as_current_span("game_started") as span:
        turn_id = data.get("turn_id", 0)
        try:
            bot.state.current_turn_id = int(turn_id)
        except (TypeError, ValueError):
            bot.state.current_turn_id = None

        span.set_attribute("turn_id", bot.state.current_turn_id or 0)
        span.set_attribute("team_id", TEAM_ID)
        log("EVENT", "game started, turn id: " + str(turn_id))

        if bot.state.current_turn_id is not None:
            await bot.price_cache.update_cache(bot.state.current_turn_id)


async def speaking_phase_started() -> None:
    log("EVENT", "speaking phase started")
    await bot.speaking_phase()


async def closed_bid_phase_started() -> None:
    log("EVENT", "closed bid phase started")
    await bot.closed_bid_phase()


async def waiting_phase_started() -> None:
    log("EVENT", "waiting phase started")
    await bot.waiting_phase()


async def serving_phase_started() -> None:
    log("EVENT", "serving phase started")
    await bot.serving_phase()


async def end_turn() -> None:
    with tracer.start_as_current_span("turn_ended") as span:
        span.set_attribute("team_id", TEAM_ID)
        span.set_attribute("turn_id", bot.state.current_turn_id or 0)

        # Statistiche finali del turno
        restaurant = await bot.fetch_restaurant()
        final_balance = restaurant.get("balance", 0)
        span.set_attribute("balance.final", float(final_balance))

        # Conteggio clienti pendenti
        total_pending = sum(len(clients)
                            for clients in bot.state.pending_serves.values())
        span.set_attribute("clients.pending", total_pending)

        # Update price cache and retrain prediction models for next turn
        if bot.state.current_turn_id is not None:
            await bot.price_cache.update_cache(bot.state.current_turn_id)
        bot.price_predictor.train_all()

        log("EVENT", "turn ended")


async def client_spawned(data: dict[str, Any]) -> None:
    await bot.handle_client(data)


async def preparation_complete(data: dict[str, Any]) -> None:
    await bot.handle_preparation_complete(data)


async def message(data: dict[str, Any]) -> None:
    sender = data.get("sender", "unknown")
    text = data.get("payload", "")
    # log("EVENT", f"message from {sender}: {text}")


async def game_phase_changed(data: dict[str, Any]) -> None:
    phase = data.get("phase", "unknown")
    handlers: dict[str, Callable[[], Awaitable[None]]] = {
        "speaking": speaking_phase_started,
        "closed_bid": closed_bid_phase_started,
        "waiting": waiting_phase_started,
        "serving": serving_phase_started,
        "stopped": end_turn,
    }
    handler = handlers.get(phase)
    if handler:
        await handler()
    else:
        log("EVENT", f"unknown phase: {phase}")


async def game_reset(data: dict[str, Any]) -> None:
    if data:
        log("EVENT", f"game reset: {data}")
    else:
        log("EVENT", "game reset")


EVENT_HANDLERS: dict[str, Callable[[dict[str, Any]], Awaitable[None]]] = {
    "game_started": game_started,
    "game_phase_changed": game_phase_changed,
    "game_reset": game_reset,
    "client_spawned": client_spawned,
    "preparation_complete": preparation_complete,
    "message": message,
}


async def dispatch_event(event_type: str, event_data: dict[str, Any]) -> None:
    handler = EVENT_HANDLERS.get(event_type)
    if not handler:
        return
    try:
        await handler(event_data)
    except Exception as exc:
        log("ERROR", f"handler failed for {event_type}: {exc}")


async def handle_line(raw_line: bytes) -> None:
    if not raw_line:
        return

    line = raw_line.decode("utf-8", errors="ignore").strip()
    if not line:
        return

    if line.startswith("data:"):
        payload = line[5:].strip()
        if payload == "connected":
            log("SSE", "connected")
            return
        line = payload

    try:
        event_json = json.loads(line)
    except json.JSONDecodeError:
        log("SSE", f"raw: {line}")
        return

    event_type = event_json.get("type", "unknown")
    event_data = event_json.get("data", {})
    if event_type != "message":
        log("SSE",
            f"event type={event_type} data={json.dumps(event_data, ensure_ascii=False)}")
    if isinstance(event_data, dict):
        await dispatch_event(event_type, event_data)
    else:
        await dispatch_event(event_type, {"value": event_data})


async def listen_once(session: aiohttp.ClientSession) -> None:
    url = f"{BASE_URL}/events/{TEAM_ID}"
    headers = {"Accept": "application/json, text/event-stream",
               "x-api-key": TEAM_API_KEY}
    log("DEBUG", f"listen_once called -> {url}")

    try:
        async with session.get(url, headers=headers) as response:
            response.raise_for_status()
            log("SSE", "connection open")
            async for line in response.content:
                await handle_line(line)
    except Exception as exc:
        log("ERROR", f"listen_once failed: {exc}")


async def listen_once_and_exit_on_drop() -> None:
    timeout = aiohttp.ClientTimeout(
        total=None, sock_connect=15, sock_read=None)

    async with aiohttp.ClientSession(timeout=timeout) as session:
        await listen_once(session)
        log("SSE", "connection closed, exiting")
