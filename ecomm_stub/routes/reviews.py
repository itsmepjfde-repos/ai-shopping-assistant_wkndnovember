from fastapi import APIRouter, HTTPException

from models.schemas import ReviewsResponse
from services.review_service import ReviewService

router = APIRouter(prefix="/reviews", tags=["reviews"])
service = ReviewService()


@router.get("/{product_id}", response_model=ReviewsResponse)
def get_reviews(product_id: int) -> ReviewsResponse:
    reviews = service.get_reviews(product_id)
    if reviews is None:
        raise HTTPException(status_code=404, detail=f"Product {product_id} was not found.")
    return ReviewsResponse(**reviews)
