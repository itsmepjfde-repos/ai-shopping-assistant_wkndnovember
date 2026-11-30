import pytest

from agents import build_product_search_query
from models import EnrichedProduct, ShoppingRequirements
from recommendation import score_product


@pytest.mark.parametrize(
    "requirements",
    [
        ShoppingRequirements(category="black jeans", colour="black"),
        ShoppingRequirements(category="jeans", colour="black"),
    ],
)
def test_search_query_does_not_repeat_colour(requirements):
    assert build_product_search_query(requirements) == "black jeans"


def test_score_applies_budget_and_availability():
    requirements = ShoppingRequirements(
        category="jeans",
        colour="black",
        max_price=2000,
        quality_requirement=True,
    )
    product = EnrichedProduct(
        id=1,
        name="Black Jeans",
        category="Fashion",
        price=1899,
        original_price=2200,
        discount_percent=14,
        availability="In Stock",
        stock_quantity=10,
        rating=4.6,
        review_count=500,
        sentiment_score=0.8,
        features=["Premium", "Black", "Stretch"],
        brand="TestBrand",
        color="Black",
        description="Premium black jeans",
        relevance_score=100,
    )

    score = score_product(product, requirements)

    assert score > 80


def test_out_of_stock_scores_zero():
    requirements = ShoppingRequirements(category="jeans")
    product = EnrichedProduct(
        id=1,
        name="Jeans",
        category="Fashion",
        price=1000,
        original_price=1000,
        discount_percent=0,
        availability="Out of Stock",
        stock_quantity=0,
        rating=5,
        review_count=100,
        sentiment_score=1,
        features=[],
        brand="TestBrand",
        color="Black",
        description="Jeans",
        relevance_score=100,
    )

    assert score_product(product, requirements) == 0
