from fastapi import APIRouter, HTTPException

from models.schemas import InventoryResponse
from services.inventory_service import InventoryService

router = APIRouter(prefix="/inventory", tags=["inventory"])
service = InventoryService()


@router.get("/{product_id}", response_model=InventoryResponse)
def get_inventory(product_id: int) -> InventoryResponse:
    inventory = service.get_inventory(product_id)
    if inventory is None:
        raise HTTPException(status_code=404, detail=f"Product {product_id} was not found.")
    return InventoryResponse(**inventory)
