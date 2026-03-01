"""
Bot agentico per Hackapizza 2.0 — Orchestratore principale.
Delega logica a src/core, src/agents, src/phases.
"""

import asyncio

from src.core.config import BASE_URL, TEAM_ID
from src.core.events import listen_once_and_exit_on_drop
from src.utils.logging_setup import LOG_FILE, SESSION_ID, log


async def main() -> None:
    log("INIT", f"team={TEAM_ID} base_url={BASE_URL} session={SESSION_ID}")
    log("INIT", f"log file: {LOG_FILE}")
    await listen_once_and_exit_on_drop()


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        log("INIT", "client stopped")
