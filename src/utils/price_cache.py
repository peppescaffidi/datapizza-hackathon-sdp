import aiohttp
import hashlib
import json
import os
from typing import Dict, List, Any, Optional

from src.core.config import BASE_URL, TEAM_API_KEY
from src.utils.logging_setup import log

# Placeholder URL - Replace with the actual blog URL you want to monitor
BLOG_URL = "https://hackablog.datapizza.tech/tag/news/"
CACHE_FILE = "price_history_cache.json"
HASH_FILE = "blog_hash.txt"

class PriceCacheManager:
    def __init__(self, blog_url: str = BLOG_URL):
        self.blog_url = blog_url
        self.cache_file = CACHE_FILE
        self.hash_file = HASH_FILE

    async def _fetch_blog_content(self) -> str:
        """Fetches the HTML content of the blog."""
        try:
            async with aiohttp.ClientSession() as session:
                async with session.get(self.blog_url) as resp:
                    resp.raise_for_status()
                    return await resp.text()
        except Exception as e:
            log("CACHE", f"Failed to fetch blog content from {self.blog_url}: {e}")
            return ""

    def _get_previous_hash(self) -> str:
        if os.path.exists(self.hash_file):
            with open(self.hash_file, "r") as f:
                return f.read().strip()
        return ""

    def _save_hash(self, current_hash: str) -> None:
        with open(self.hash_file, "w") as f:
            f.write(current_hash)

    def _empty_cache(self) -> None:
        """Empties the local JSON cache file."""
        if os.path.exists(self.cache_file):
            os.remove(self.cache_file)
        log("CACHE", "Cache emptied because blog content changed or cache didn't exist.")

    def read_cache(self) -> Dict[str, Any]:
        """Reads the cache file from disk."""
        if os.path.exists(self.cache_file):
            with open(self.cache_file, "r") as f:
                try:
                    return json.load(f)
                except json.JSONDecodeError:
                    return {"max_turn_fetched": 0, "history": {}}
        return {"max_turn_fetched": 0, "history": {}}

    def _save_cache(self, data: Dict[str, Any]) -> None:
        """Writes the cache data to disk."""
        with open(self.cache_file, "w") as f:
            json.dump(data, f, indent=2)

    async def _fetch_turn_bids(self, turn_id: int) -> Optional[List[Dict[str, Any]]]:
        """Fetches the bid history for a specific turn from the server.
        Returns None on error (so caller knows not to advance max_turn)."""
        url = f"{BASE_URL}/bid_history?turn_id={turn_id}"
        headers = {"x-api-key": TEAM_API_KEY, "Accept": "application/json"}
        try:
            async with aiohttp.ClientSession() as session:
                async with session.get(url, headers=headers) as resp:
                    if resp.status != 200:
                        log("CACHE", f"Failed to fetch bid history for turn {turn_id}, status: {resp.status}")
                        return None
                    return await resp.json()
        except Exception as e:
            log("CACHE", f"Failed to fetch bid history for turn {turn_id}: {e}")
            return None

    async def update_cache(self, current_turn_id: int) -> None:
        """
        Checks if the blog has changed, clears the cache if so,
        and fetches all missing bid history up to the current turn.
        """
        # 1. Fetch blog and check for changes
        blog_content = await self._fetch_blog_content()
        if blog_content:
            current_hash = hashlib.md5(blog_content.encode('utf-8')).hexdigest()
            previous_hash = self._get_previous_hash()

            if current_hash != previous_hash:
                log("CACHE", "Blog content changed! Emptying cache...")
                self._empty_cache()
                self._save_hash(current_hash)
            else:
                log("CACHE", "Blog content unchanged. Cache is valid.")

        # 2. Update cache with bid histories
        cache_data = self.read_cache()
        max_turn = cache_data.get("max_turn_fetched", 0)
        history = cache_data.get("history", {})

        # Recovery: if max_turn > 0 but history is empty, previous fetches failed — reset
        if max_turn > 0 and not history:
            log("CACHE", f"History empty but max_turn_fetched={max_turn}, resetting to refetch.")
            max_turn = 0

        # Only fetch the current turn if we haven't already
        if current_turn_id > max_turn:
            bids = await self._fetch_turn_bids(current_turn_id)
            if bids is None:
                log("CACHE", f"Failed to fetch bids for turn {current_turn_id}.")
                return
            
            for bid in bids:
                ing_field = bid.get("ingredient")
                if isinstance(ing_field, dict):
                    ing = ing_field.get("name")
                else:
                    ing = ing_field or bid.get("ingredient_name")
                price = bid.get("priceForEach") or bid.get("price") or bid.get("bid")

                if ing and price is not None:
                    if ing not in history:
                        history[ing] = []
                    history[ing].append(price)

            cache_data["max_turn_fetched"] = current_turn_id
            cache_data["history"] = history
            self._save_cache(cache_data)
            log("CACHE", f"Cache updated for turn {current_turn_id}. Total ingredients tracked: {len(history)}.")

    def get_average_price(self, ingredient: str) -> float:
        """Utility to get the average historic price for an ingredient."""
        cache_data = self.read_cache()
        history = cache_data.get("history", {})
        prices = history.get(ingredient, [])
        if not prices:
            return 0.0
        return sum(prices) / len(prices)
