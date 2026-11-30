import json
from pathlib import Path
from typing import Optional

from utils.search_util import calculate_relevance, product_search_text

DATA_DIR = Path(__file__).resolve().parents[1] / "data"


class ProductService:
    def __init__(self) -> None:
        self._products_path = DATA_DIR / "products.json"

    def _load(self) -> list[dict[str, object]]:
        with self._products_path.open("r", encoding="utf-8") as file:
            return json.load(file)

    def search(self, query: Optional[str]) -> list[dict[str, object]]:
        products = self._load()
        if not query or not query.strip():
            return [
                {
                    "product_id": product["product_id"],
                    "name": product["name"],
                    "category": product["category"],
                    "relevance_score": 100.0,
                }
                for product in products
            ]

        results: list[dict[str, object]] = []
        for product in products:
            score = calculate_relevance(query, product_search_text(product))
            if score >= 85:
                results.append(
                    {
                        "product_id": product["product_id"],
                        "name": product["name"],
                        "category": product["category"],
                        "relevance_score": score,
                    }
                )
        return sorted(results, key=lambda item: item["relevance_score"], reverse=True)

    def get_product(self, product_id: int) -> Optional[dict[str, object]]:
        return next(
            (product for product in self._load() if product["product_id"] == product_id),
            None,
        )
