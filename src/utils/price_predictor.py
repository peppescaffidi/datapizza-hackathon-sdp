"""
Price predictor — per-ingredient linear regression on bid history.

Trains a simple y = slope*x + intercept model per ingredient using
historical auction prices from PriceCacheManager. Falls back to a
heuristic (average * 1.1) when fewer than 3 data points are available.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

from src.utils.logging_setup import log

if TYPE_CHECKING:
    from src.utils.price_cache import PriceCacheManager


class PricePredictor:
    def __init__(self, price_cache: PriceCacheManager):
        self.price_cache = price_cache
        self.models: dict[str, tuple[float, float]] = {}  # ingredient -> (slope, intercept)

    def train_all(self) -> None:
        """Train one linear model per ingredient from cached history."""
        cache_data = self.price_cache.read_cache()
        history = cache_data.get("history", {})
        self.models.clear()

        for ingredient, prices in history.items():
            if len(prices) >= 3:
                self.models[ingredient] = self._fit(prices)

        log("PREDICTOR",
            f"trained {len(self.models)} models, "
            f"{len(history) - len(self.models)} using heuristic fallback")

    def predict(self, ingredient: str) -> float:
        """Predict bid price. Uses linear model if available, else heuristic."""
        if ingredient in self.models:
            slope, intercept = self.models[ingredient]
            cache_data = self.price_cache.read_cache()
            prices = cache_data.get("history", {}).get(ingredient, [])
            next_idx = len(prices)
            predicted = slope * next_idx + intercept
            return max(1.0, round(predicted, 2))

        return self._heuristic(ingredient)

    def _heuristic(self, ingredient: str) -> float:
        """Fallback for < 3 data points: average * 1.1, or conservative default."""
        cache_data = self.price_cache.read_cache()
        prices = cache_data.get("history", {}).get(ingredient, [])
        if prices:
            return max(1.0, round(sum(prices) / len(prices) * 1.1, 2))
        return 5.0

    @staticmethod
    def _fit(prices: list[float]) -> tuple[float, float]:
        """Ordinary least-squares for y = slope*x + intercept."""
        n = len(prices)
        xs = list(range(n))
        sum_x = sum(xs)
        sum_y = sum(prices)
        sum_xy = sum(x * y for x, y in zip(xs, prices))
        sum_x2 = sum(x * x for x in xs)
        denom = n * sum_x2 - sum_x * sum_x
        if denom == 0:
            return (0.0, sum_y / n)
        slope = (n * sum_xy - sum_x * sum_y) / denom
        intercept = (sum_y - slope * sum_x) / n
        return (slope, intercept)
