import asyncio
from types import SimpleNamespace
from unittest.mock import AsyncMock

from agents import ShoppingAssistant
from models import (
    EnrichedProduct,
    InventoryInfo,
    PricingInfo,
    ProductDetails,
    ReviewItem,
    ReviewsInfo,
    SearchResult,
    ShoppingRequirements,
)


class FakeTool:
    def __init__(self, handler):
        self.handler = handler
        self.calls = []

    async def ainvoke(self, call_input):
        self.calls.append(call_input)
        return self.handler(call_input)


def test_rejected_candidates_are_not_enriched_or_recommended():
    async def run():
        assistant = object.__new__(ShoppingAssistant)
        assistant.settings = SimpleNamespace(shortlist_limit=5)
        search_results = [
            SearchResult(product_id=1, name="Over Budget", category="Fashion", relevance_score=100),
            SearchResult(product_id=2, name="Out of Stock", category="Fashion", relevance_score=95),
            SearchResult(product_id=3, name="Eligible Jeans", category="Fashion", relevance_score=90),
        ]
        assistant.tools = {
            "product_search": FakeTool(lambda _: search_results),
            "pricing": FakeTool(lambda data: PricingInfo(
                product_id=data["product_id"],
                price={1: 2500, 2: 1500, 3: 1700}[data["product_id"]],
                discount_percent=0,
                final_price={1: 2500, 2: 1500, 3: 1700}[data["product_id"]],
            )),
            "inventory": FakeTool(lambda data: InventoryInfo(
                product_id=data["product_id"],
                stock_quantity=0 if data["product_id"] == 2 else 5,
                available=data["product_id"] != 2,
            )),
            "product_details": FakeTool(lambda data: ProductDetails(
                product_id=data["product_id"],
                name="Eligible Jeans",
                description="Black jeans",
                category="Fashion",
                brand="Test Brand",
                color="Black",
                quality="Good",
            )),
            "reviews": FakeTool(lambda data: ReviewsInfo(
                product_id=data["product_id"],
                average_rating=4.5,
                reviews=[ReviewItem(
                    reviewer_name="Customer",
                    rating=5,
                    review_text="Excellent quality.",
                )],
            )),
        }
        assistant.identify_requirements = AsyncMock(return_value=ShoppingRequirements(
            category="jeans",
            colour="black",
            max_price=2000,
        ))

        result = await assistant.run("Black jeans under ₹2000")

        assert [call["product_id"] for call in assistant.tools["pricing"].calls] == [1, 2, 3]
        assert [call["product_id"] for call in assistant.tools["inventory"].calls] == [1, 2, 3]
        assert [call["product_id"] for call in assistant.tools["product_details"].calls] == [3]
        assert [call["product_id"] for call in assistant.tools["reviews"].calls] == [3]
        assert [item["product_id"] for item in result["recommended_products"]] == [3]

        screening_event = next(
            event for event in result["execution_trace"]
            if event["kind"] == "screening"
        )
        assert [item["eligible"] for item in screening_event["output"]["evaluations"]] == [
            False,
            False,
            True,
        ]
        recommendation_event = next(
            event for event in result["execution_trace"]
            if event["kind"] == "recommendation"
        )
        assert [
            item["id"]
            for item in recommendation_event["input"]["enriched_products"]
        ] == [3]

    asyncio.run(run())


def test_shortlist_limit_is_applied_after_price_screening():
    async def run():
        assistant = object.__new__(ShoppingAssistant)
        assistant.settings = SimpleNamespace(shortlist_limit=3)
        candidates = [
            SearchResult(
                product_id=product_id,
                name=f"Laptop {product_id}",
                category="Laptops",
                relevance_score=100 - index,
            )
            for index, product_id in enumerate([17, 18, 19, 20, 21, 22, 24])
        ]
        final_prices = {
            17: 36145.20,
            18: 23785.94,
            19: 32425.63,
            20: 31139.89,
            21: 38770.03,
            22: 30496.65,
            24: 30600.40,
        }
        names = {candidate.product_id: candidate.name for candidate in candidates}
        assistant.tools = {
            "product_search": FakeTool(lambda _: candidates),
            "pricing": FakeTool(lambda data: PricingInfo(
                product_id=data["product_id"],
                price=final_prices[data["product_id"]],
                discount_percent=0,
                final_price=final_prices[data["product_id"]],
            )),
            "inventory": FakeTool(lambda data: InventoryInfo(
                product_id=data["product_id"],
                stock_quantity=10,
                available=True,
            )),
            "product_details": FakeTool(lambda data: ProductDetails(
                product_id=data["product_id"],
                name=names[data["product_id"]],
                description="Laptop for everyday work.",
                category="Laptops",
                brand="TechNova",
                color="Silver",
                quality="Good",
            )),
            "reviews": FakeTool(lambda data: ReviewsInfo(
                product_id=data["product_id"],
                average_rating=5.0,
                reviews=[ReviewItem(
                    reviewer_name="Customer",
                    rating=5,
                    review_text="Excellent product.",
                )],
            )),
        }
        assistant.identify_requirements = AsyncMock(return_value=ShoppingRequirements(
            category="laptop",
            max_price=31000,
        ))

        result = await assistant.run("laptops under 31000")

        assert [call["product_id"] for call in assistant.tools["pricing"].calls] == [
            17, 18, 19, 20, 21, 22, 24
        ]
        assert [call["product_id"] for call in assistant.tools["inventory"].calls] == [
            17, 18, 19, 20, 21, 22, 24
        ]
        assert [call["product_id"] for call in assistant.tools["product_details"].calls] == [
            18, 22, 24
        ]
        assert {
            item["product_id"] for item in result["recommended_products"]
        } == {18, 22, 24}

    asyncio.run(run())


def test_recommendation_returns_all_products_within_configured_limit():
    async def run():
        assistant = object.__new__(ShoppingAssistant)
        assistant.settings = SimpleNamespace(shortlist_limit=10)
        product_ids = [9, 10, 11, 12, 14, 15]
        products = [
            EnrichedProduct(
                id=product_id,
                name=f"Gift {product_id}",
                category="Gifts",
                price=1000,
                original_price=1000,
                discount_percent=0,
                availability="In Stock",
                stock_quantity=1,
                rating=4.5,
                review_count=1,
                sentiment_score=0.5,
                features=[],
                brand="Test",
                description="Gift",
                relevance_score=100,
                match_score=80,
            )
            for product_id in product_ids
        ]

        result = await assistant.recommend(
            "birthday gift for my girlfriend",
            ShoppingRequirements(category="gift"),
            products,
        )

        assert [
            item.product_id for item in result.recommended_products
        ] == product_ids

    asyncio.run(run())


def test_recommendation_handles_no_eligible_products():
    async def run():
        assistant = object.__new__(ShoppingAssistant)
        assistant.settings = SimpleNamespace(shortlist_limit=10)

        result = await assistant.recommend(
            "women's high-rise black jeans, only show if available",
            ShoppingRequirements(category="jeans", availability_required=True),
            [],
        )

        assert result.recommended_products == []
        assert result.comparison == []
        assert result.confidence_score == 0

    asyncio.run(run())
