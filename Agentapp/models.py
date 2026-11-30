from typing import Literal

from pydantic import BaseModel, Field


class ShoppingRequirements(BaseModel):
    category: str | None = Field(
        default=None,
        description="Product type only, e.g. 'jeans'; do not include colour, brand, or other modifiers.",
    )
    desired_attributes: list[str] = Field(
        default_factory=list,
        description="Other explicit product attributes; exclude category, colour, brand, budget, and quality.",
    )
    max_price: float | None = Field(
        default=None,
        ge=0,
        description="Maximum budget in numeric INR, for requests such as under, less than, or up to.",
    )
    min_price: float | None = Field(
        default=None,
        ge=0,
        description="Minimum budget in numeric INR, for requests such as above or at least.",
    )
    colour: str | None = Field(
        default=None,
        description="Requested colour only, separate from the product category.",
    )
    brand: str | None = Field(
        default=None,
        description="Requested brand only.",
    )
    quality_requirement: bool = Field(
        default=False,
        description="True only when the customer explicitly asks for good/high quality.",
    )
    review_requirement: bool = Field(
        default=False,
        description="True only when the customer explicitly asks for reviews or customer feedback.",
    )
    min_rating: float | None = Field(
        default=None,
        ge=0,
        le=5,
        description="Minimum requested rating on a 0-5 scale; null if no threshold was stated.",
    )
    min_review_count: int | None = Field(
        default=None,
        ge=0,
        description="Minimum requested number of reviews; null if no threshold was stated.",
    )
    performance_expectation: str | None = Field(
        default=None,
        description="Explicit performance need, e.g. 'programming' or 'running'; null if unspecified.",
    )
    availability_required: bool = Field(
        default=True,
        description="Whether the customer requires the item to be available for purchase.",
    )


class SearchResult(BaseModel):
    product_id: int
    name: str
    category: str
    relevance_score: float


class ProductDetails(BaseModel):
    product_id: int
    name: str
    description: str
    category: str
    brand: str
    color: str | None = None
    quality: str | None = None
    performance: str | None = None
    occasion: str | None = None
    gender: str | None = None


class PricingInfo(BaseModel):
    product_id: int
    price: float
    discount_percent: int
    final_price: float


class InventoryInfo(BaseModel):
    product_id: int
    stock_quantity: int
    available: bool


class CandidateScreening(BaseModel):
    search_result: SearchResult
    pricing: PricingInfo | None = None
    inventory: InventoryInfo | None = None
    eligible: bool = False
    rejection_reasons: list[str] = Field(default_factory=list)


class ReviewItem(BaseModel):
    reviewer_name: str
    rating: int = Field(ge=1, le=5)
    review_text: str


class ReviewsInfo(BaseModel):
    product_id: int
    average_rating: float
    reviews: list[ReviewItem]


class EnrichedProduct(BaseModel):
    id: int
    name: str
    category: str
    price: float
    original_price: float
    discount_percent: int
    availability: Literal["In Stock", "Out of Stock"]
    stock_quantity: int
    rating: float
    review_count: int
    sentiment_score: float
    features: list[str]
    brand: str
    color: str | None = None
    description: str
    relevance_score: float
    match_score: float = 0.0


class QueryPlanStep(BaseModel):
    step: int
    action: str
    tools: list[str]
    parallel: bool = False


class QueryPlan(BaseModel):
    steps: list[QueryPlanStep]


class ComparisonRow(BaseModel):
    product: str
    price: float
    rating: float
    reviews: int
    availability: str
    match_score: float


class Recommendation(BaseModel):
    product_id: int
    name: str
    score: float = Field(ge=0, le=100)
    reasoning: list[str]


class RecommendationResponse(BaseModel):
    customer_query: str
    identified_requirements: ShoppingRequirements
    recommended_products: list[Recommendation]
    comparison: list[ComparisonRow]
    recommendation_reasoning: list[dict[str, object]]
    confidence_score: float = Field(ge=0, le=1)
