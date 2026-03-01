"""
Configuration — constants, LLM client, team credentials.
"""

import os

from datapizza.clients.openai_like import OpenAILikeClient
from dotenv import load_dotenv

load_dotenv()

TEAM_ID = 7
TEAM_API_KEY = os.getenv("TEAM_API_KEY_SERVER", "")
TEAM_API_KEY_REGOLO = os.getenv("TEAM_API_KEY_REGOLO", "")

# TEAM_ID = os.getenv("TEAM_ID")
# TEAM_API_KEY = os.getenv("TEAM_API_KEY_SERVER")
BASE_URL = "https://hackapizza.datapizza.tech"
# BASE_URL = "http://localhost:8000"

if not TEAM_API_KEY or not TEAM_ID:
    raise SystemExit("Set TEAM_API_KEY_SERVER and TEAM_ID")

# ── LLM Client (datapizza-ai OpenAILikeClient per gpt-oss-120b via Regolo) ──
REGOLO_BASE_URL = "https://api.regolo.ai/v1"
LLM_MODEL = "gpt-oss-120b"

QUANTITY_PER_INGREDIENT = 5
MARGIN = 3
N_RECIPES = 30
BID_BUDGET_FRACTION = 0.2
BID_MARKUP = 1.30       # bid 15% above predicted price to win the auction
BID_PRICE_MIN = 1.0     # floor: never bid below 1
BID_PRICE_MAX = 50.0    # ceiling: never overpay for a single unit

llm_client = OpenAILikeClient(
    api_key=TEAM_API_KEY_REGOLO,
    model=LLM_MODEL,
    base_url=REGOLO_BASE_URL,
)
