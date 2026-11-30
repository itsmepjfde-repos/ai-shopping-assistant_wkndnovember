import json
from pathlib import Path
from typing import Optional

DATA_DIR = Path(__file__).resolve().parents[1] / "data"


class InventoryService:
    def __init__(self) -> None:
        self._inventory_path = DATA_DIR / "inventory.json"

    def get_inventory(self, product_id: int) -> Optional[dict[str, object]]:
        with self._inventory_path.open("r", encoding="utf-8") as file:
            records = json.load(file)
        return next(
            (record for record in records if record["product_id"] == product_id),
            None,
        )
