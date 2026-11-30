from fastapi import APIRouter, HTTPException

from models.schemas import PricingResponse
from services.pricing_service import PricingService

router = APIRouter(prefix="/pricing", tags=["pricing"])
service = PricingService()


@router.get("/{product_id}", response_model=PricingResponse)
def get_pricing(product_id: int) -> PricingResponse:
    pricing = service.get_pricing(product_id)
    if pricing is None:
        raise HTTPException(status_code=404, detail=f"Product {product_id} was not found.")
    return PricingResponse(**pricing)
