"""
Session logging setup — file + stream handlers, sales logger.
"""

import json
import logging
import uuid
from datetime import datetime
from pathlib import Path
from typing import Any

# ── Session logging setup ────────────────────────────────────────────────────
SESSION_ID = datetime.now().strftime("%Y%m%d_%H%M%S") + \
    "_" + uuid.uuid4().hex[:6]
LOG_DIR = Path("logs")
LOG_DIR.mkdir(exist_ok=True)
LOG_FILE = LOG_DIR / f"session_{SESSION_ID}.log"
SALES_LOG_FILE = LOG_DIR / f"sales_{SESSION_ID}.log"

_logger = logging.getLogger("bot")
_logger.setLevel(logging.DEBUG)
_fmt = logging.Formatter(
    fmt="%(asctime)s [%(session)s] [%(tag)-12s] %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
)
_file_handler = logging.FileHandler(LOG_FILE, encoding="utf-8")
_file_handler.setLevel(logging.DEBUG)
_file_handler.setFormatter(_fmt)
_stream_handler = logging.StreamHandler()
_stream_handler.setLevel(logging.DEBUG)
_stream_handler.setFormatter(_fmt)
_logger.addHandler(_file_handler)
_logger.addHandler(_stream_handler)

# ── Sales specific logging ───────────────────────────────────────────────────
_sales_logger = logging.getLogger("sales")
_sales_logger.setLevel(logging.DEBUG)
_sales_file_handler = logging.FileHandler(SALES_LOG_FILE, encoding="utf-8")
_sales_file_handler.setLevel(logging.DEBUG)
_sales_file_handler.setFormatter(logging.Formatter(
    fmt="%(asctime)s [%(session)s] %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
))
_sales_logger.addHandler(_sales_file_handler)


def log_sales(message: str) -> None:
    """Log specific to sales tracking to understand why dishes aren't selling."""
    _sales_logger.info(message, extra={"session": SESSION_ID})
# ─────────────────────────────────────────────────────────────────────────────


def log(tag: str, message: str) -> None:
    _logger.info(message, extra={"session": SESSION_ID, "tag": tag})


def log_server_response(tag: str, url: str, status: int, body: Any) -> None:
    body_str = json.dumps(body, ensure_ascii=False,
                          indent=2) if not isinstance(body, str) else body
    _logger.debug(
        f"SERVER RESPONSE url={url} status={status}\n{body_str}",
        extra={"session": SESSION_ID, "tag": tag},
    )


print(f"[SESSION] Logging to {LOG_FILE}")
print(f"[SESSION] Sales logging to {SALES_LOG_FILE}")
