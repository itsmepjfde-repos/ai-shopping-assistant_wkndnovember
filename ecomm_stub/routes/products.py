from typing import Optional

from fastapi import APIRouter, HTTPException, Query

from models.schemas import ProductDetailResponse, ProductSearchResponse
from services.product_service import ProductService

router = APIRouter(prefix="/products", tags=["products"])
service = ProductService()


@router.get("", response_model=list[ProductSearchResponse])
@router.get("/", response_model=list[ProductSearchResponse], include_in_schema=False)
def search_products(
    q: Optional[str] = Query(default=None, description="Search by name, description, category, or tags"),
) -> list[ProductSearchResponse]:
    return service.search(q)


@router.get("/{product_id}", response_model=ProductDetailResponse)
def get_product(product_id: int) -> ProductDetailResponse:
    product = service.get_product(product_id)
    if product is None:
        raise HTTPException(status_code=404, detail=f"Product {product_id} was not found.")
    return ProductDetailResponse(**product)
