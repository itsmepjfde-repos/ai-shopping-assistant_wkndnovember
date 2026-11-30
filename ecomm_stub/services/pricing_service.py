import json
from pathlib import Path
from typing import Optional

DATA_DIR = Path(__file__).resolve().parents[1] / "data"


class PricingService:
    def __init__(self) -> None:
        self._pricing_path = DATA_DIR / "pricing.json"

    def get_pricing(self, product_id: int) -> Optional[dict[str, object]]:
        with self._pricing_path.open("r", encoding="utf-8") as file:
            records = json.load(file)
        return next(
            (record for record in records if record["product_id"] == product_id),
            None,
        )
