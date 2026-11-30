from typing import List, Optional

from pydantic import BaseModel, Field


class ProductSearchResponse(BaseModel):
    product_id: int
    name: str
    category: str
    relevance_score: float = Field(ge=0, le=100)


class ProductDetailResponse(BaseModel):
    product_id: int
    name: str
    description: str
    category: str
    brand: str
    color: Optional[str] = None
    quality: Optional[str] = None
    performance: Optional[str] = None
    occasion: Optional[str] = None
    gender: Optional[str] = None


class PricingResponse(BaseModel):
    product_id: int
    price: float
    discount_percent: int
    final_price: float


class InventoryResponse(BaseModel):
    product_id: int
    stock_quantity: int
    available: bool


class ReviewItem(BaseModel):
    reviewer_name: str
    rating: int = Field(ge=1, le=5)
    review_text: str


class ReviewsResponse(BaseModel):
    product_id: int
    average_rating: float
    reviews: List[ReviewItem]
