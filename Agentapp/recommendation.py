import asyncio
import logging

from langchain_core.output_parsers import PydanticOutputParser

from models import (
    EnrichedProduct,
    Recommendation,
    ReviewsInfo,
    ShoppingRequirements,
)

logger = logging.getLogger(__name__)


def calculate_sentiment(reviews: ReviewsInfo) -> float:
    if not reviews.reviews:
        return 0.0
    positive_words = (
        "excellent",
        "good",
        "great",
        "best",
        "quality",
        "comfortable",
        "perfect",
        "works",
        "love",
    )
    scores: list[float] = []
    for review in reviews.reviews:
        text_score = sum(
            1 if word in review.review_text.lower() else 0
            for word in positive_words
        )
        normalized = min(1.0, max(-1.0, (review.rating - 3.0) / 2.0 + 0.12 * text_score))
        scores.append(normalized)
    return round(sum(scores) / len(scores), 3)


def score_product(
    product: EnrichedProduct,
    requirements: ShoppingRequirements,
) -> float:
    score = 0.0

    if product.availability != "In Stock":
        return 0.0
    score += 25

    if requirements.max_price is not None:
        score += 20 if product.price <= requirements.max_price else -25
    elif requirements.min_price is not None:
        score += 10 if product.price >= requirements.min_price else -10
    else:
        score += 12

    if requirements.colour:
        score += 12 if requirements.colour.lower() in (product.color or "").lower() else -8

    if requirements.brand:
        score += 12 if requirements.brand.lower() in product.brand.lower() else -8

    rating_score = min(product.rating / 5.0, 1.0)
    score += 18 * rating_score

    score += 13 * ((product.sentiment_score + 1.0) / 2.0)

    haystack = " ".join(product.features).lower()
    attribute_matches = sum(
        1
        for attribute in requirements.desired_attributes
        if attribute.lower() in haystack
    )
    if requirements.desired_attributes:
        score += 10 * (attribute_matches / len(requirements.desired_attributes))

    if requirements.performance_expectation:
        score += 5 if requirements.performance_expectation.lower() in haystack else -3

    if requirements.quality_requirement:
        score += 5 if "premium" in haystack or "good" in haystack else 0

    if requirements.min_rating is not None and product.rating < requirements.min_rating:
        score -= 20

    if requirements.min_review_count is not None and product.review_count < requirements.min_review_count:
        score -= 10

    return round(max(0.0, min(100.0, score)), 2)


def build_reasoning(product: EnrichedProduct, requirements: ShoppingRequirements) -> list[str]:
    reasons: list[str] = []
    if requirements.colour and product.color:
        reasons.append(
            f"Colour matches the request: {product.color}."
            if requirements.colour.lower() in product.color.lower()
            else f"Colour is {product.color}; the requested colour was {requirements.colour}."
        )
    if requirements.max_price is not None:
        reasons.append(
            f"Price is ₹{product.price:.2f}, within the ₹{requirements.max_price:.2f} budget."
            if product.price <= requirements.max_price
            else f"Price is ₹{product.price:.2f}, above the ₹{requirements.max_price:.2f} budget."
        )
    reasons.append(f"Customer rating is {product.rating:.1f}/5 across {product.review_count} reviews.")
    reasons.append(
        "Positive review sentiment."
        if product.sentiment_score >= 0.2
        else "Mixed or limited review sentiment."
    )
    reasons.append("Currently in stock." if product.availability == "In Stock" else "Currently out of stock.")
    return reasons
