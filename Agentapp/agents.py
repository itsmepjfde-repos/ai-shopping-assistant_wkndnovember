import asyncio
import json
import logging
from contextvars import ContextVar
from datetime import datetime, timezone
from time import perf_counter
from typing import Any

import httpx
from langchain.agents import create_agent
from langchain_core.output_parsers import PydanticOutputParser

from app_config import Settings
from model_factory import build_chat_model
from models import (
    CandidateScreening,
    ComparisonRow,
    EnrichedProduct,
    QueryPlan,
    QueryPlanStep,
    Recommendation,
    RecommendationResponse,
    ShoppingRequirements,
)
from prompts import INTENT_PROMPT, RECOMMENDATION_PROMPT
from recommendation import build_reasoning, calculate_sentiment, score_product
from services import EcommerceAPIClient
from tools import build_tools

logger = logging.getLogger(__name__)
_active_execution_trace: ContextVar[list[dict[str, Any]] | None] = ContextVar(
    "active_execution_trace",
    default=None,
)


class ShoppingWorkflowError(RuntimeError):
    def __init__(self, message: str, execution_trace: list[dict[str, Any]]) -> None:
        super().__init__(message)
        self.execution_trace = execution_trace


def _json_safe(value: Any) -> Any:
    if hasattr(value, "model_dump"):
        return value.model_dump(mode="json")
    if isinstance(value, dict):
        return {str(key): _json_safe(item) for key, item in value.items()}
    if isinstance(value, (list, tuple)):
        return [_json_safe(item) for item in value]
    return value


def _record_execution_event(
    *,
    kind: str,
    name: str,
    call_input: Any,
    call_output: Any = None,
    status: str,
    duration_ms: float,
    error: Exception | None = None,
) -> None:
    event: dict[str, Any] = {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "kind": kind,
        "name": name,
        "status": status,
        "duration_ms": round(duration_ms, 2),
        "input": _json_safe(call_input),
        "output": _json_safe(call_output),
    }
    if error is not None:
        event["error"] = {
            "type": type(error).__name__,
            "message": str(error),
        }

    trace = _active_execution_trace.get()
    if trace is not None:
        trace.append(event)
    logger.info("execution_event=%s", json.dumps(event, ensure_ascii=False, default=str))


def build_product_search_query(requirements: ShoppingRequirements) -> str:
    parts = [
        requirements.colour,
        requirements.category,
        requirements.brand,
        *requirements.desired_attributes,
    ]
    words: list[str] = []
    seen: set[str] = set()
    for part in parts:
        if not part:
            continue
        for word in part.split():
            normalized = word.casefold().strip(" ,.;:")
            if normalized and normalized not in seen:
                words.append(word.strip(" ,.;:"))
                seen.add(normalized)
    return " ".join(words)


class ShoppingAssistant:
    def __init__(self, settings: Settings) -> None:
        self.settings = settings
        self.model = build_chat_model(settings)
        self.client = EcommerceAPIClient(
            settings.mock_api_url,
            settings.mock_api_timeout_seconds,
            settings.mock_api_max_retries,
        )
        self.tools = {tool.name: tool for tool in build_tools(self.client)}
        self.agent_executor = create_agent(
            model=self.model,
            tools=list(self.tools.values()),
            system_prompt="You are a shopping assistant with access to commerce tools.",
        )

    async def _invoke_llm_chain(
        self,
        name: str,
        chain: Any,
        chain_input: dict[str, Any],
    ) -> Any:
        started = perf_counter()
        try:
            result = await chain.ainvoke(chain_input)
        except Exception as exc:
            _record_execution_event(
                kind="llm",
                name=name,
                call_input=chain_input,
                status="error",
                duration_ms=(perf_counter() - started) * 1000,
                error=exc,
            )
            raise

        _record_execution_event(
            kind="llm",
            name=name,
            call_input=chain_input,
            call_output=result,
            status="success",
            duration_ms=(perf_counter() - started) * 1000,
        )
        return result

    async def _invoke_tool(self, name: str, tool_input: dict[str, Any]) -> Any:
        started = perf_counter()
        try:
            result = await self.tools[name].ainvoke(tool_input)
        except Exception as exc:
            _record_execution_event(
                kind="tool",
                name=name,
                call_input=tool_input,
                status="error",
                duration_ms=(perf_counter() - started) * 1000,
                error=exc,
            )
            raise

        _record_execution_event(
            kind="tool",
            name=name,
            call_input=tool_input,
            call_output=result,
            status="success",
            duration_ms=(perf_counter() - started) * 1000,
        )
        return result

    async def identify_requirements(self, query: str) -> ShoppingRequirements:
        parser = PydanticOutputParser(pydantic_object=ShoppingRequirements)
        chain = INTENT_PROMPT | self.model | parser
        result = await self._invoke_llm_chain("intent_extraction", chain, {
            "query": query,
            "format_instructions": parser.get_format_instructions(),
        })
        return result

    def create_plan(self, requirements: ShoppingRequirements) -> QueryPlan:
        del requirements
        return QueryPlan(
            steps=[
                QueryPlanStep(
                    step=1,
                    action="Search for products matching the product type and requested attributes.",
                    tools=["product_search"],
                ),
                QueryPlanStep(
                    step=2,
                    action="Fetch pricing and inventory in parallel for all search candidates.",
                    tools=["pricing", "inventory"],
                    parallel=True,
                ),
                QueryPlanStep(
                    step=3,
                    action="Reject out-of-stock products and products outside the requested price range.",
                    tools=[],
                ),
                QueryPlanStep(
                    step=4,
                    action="Apply the shortlist limit to eligible products.",
                    tools=[],
                ),
                QueryPlanStep(
                    step=5,
                    action="Fetch product details and reviews in parallel only for eligible products.",
                    tools=["product_details", "reviews"],
                    parallel=True,
                ),
                QueryPlanStep(
                    step=6,
                    action="Rank only successfully enriched eligible products.",
                    tools=[],
                ),
            ]
        )

    async def search_products(self, requirements: ShoppingRequirements) -> list[Any]:
        query = build_product_search_query(requirements)
        result = await self._invoke_tool(
            "product_search",
            {"query": query or "products"},
        )
        return result

    async def screen_candidate(
        self,
        search_result: Any,
        requirements: ShoppingRequirements,
    ) -> CandidateScreening:
        product_id = search_result.product_id
        pricing, inventory = await asyncio.gather(
            self._invoke_tool("pricing", {"product_id": product_id}),
            self._invoke_tool("inventory", {"product_id": product_id}),
            return_exceptions=True,
        )

        for result in (pricing, inventory):
            if isinstance(result, BaseException) and not isinstance(result, Exception):
                raise result

        rejection_reasons: list[str] = []
        if isinstance(pricing, Exception):
            rejection_reasons.append(f"Pricing lookup failed: {pricing}")
            pricing = None
        if isinstance(inventory, Exception):
            rejection_reasons.append(f"Inventory lookup failed: {inventory}")
            inventory = None

        if inventory is not None and not inventory.available:
            rejection_reasons.append("Out of stock.")
        if pricing is not None and requirements.max_price is not None:
            if pricing.final_price > requirements.max_price:
                rejection_reasons.append(
                    f"Final price ₹{pricing.final_price:.2f} exceeds the "
                    f"₹{requirements.max_price:.2f} maximum."
                )
        if pricing is not None and requirements.min_price is not None:
            if pricing.final_price < requirements.min_price:
                rejection_reasons.append(
                    f"Final price ₹{pricing.final_price:.2f} is below the "
                    f"₹{requirements.min_price:.2f} minimum."
                )

        return CandidateScreening(
            search_result=search_result,
            pricing=pricing,
            inventory=inventory,
            eligible=not rejection_reasons,
            rejection_reasons=rejection_reasons,
        )

    async def screen_candidates(
        self,
        search_results: list[Any],
        requirements: ShoppingRequirements,
    ) -> list[CandidateScreening]:
        started = perf_counter()
        screenings = await asyncio.gather(*[
            self.screen_candidate(search_result, requirements)
            for search_result in search_results
        ])
        evaluations = [
            {
                "product_id": screening.search_result.product_id,
                "final_price": (
                    screening.pricing.final_price if screening.pricing is not None else None
                ),
                "available": (
                    screening.inventory.available if screening.inventory is not None else None
                ),
                "eligible": screening.eligible,
                "rejection_reasons": screening.rejection_reasons,
            }
            for screening in screenings
        ]
        _record_execution_event(
            kind="screening",
            name="price_inventory_gate",
            call_input={
                "max_price": requirements.max_price,
                "min_price": requirements.min_price,
                "candidate_ids": [
                    result.product_id for result in search_results
                ],
            },
            call_output={"evaluations": evaluations},
            status="success",
            duration_ms=(perf_counter() - started) * 1000,
        )
        return [screening for screening in screenings if screening.eligible]

    async def enrich_product(
        self,
        screening: CandidateScreening,
        requirements: ShoppingRequirements,
    ) -> EnrichedProduct | None:
        product_id = screening.search_result.product_id
        if not screening.eligible or screening.pricing is None or screening.inventory is None:
            raise ValueError(f"Product {product_id} did not pass price and inventory screening.")
        try:
            details, reviews = await asyncio.gather(
                self._invoke_tool("product_details", {"product_id": product_id}),
                self._invoke_tool("reviews", {"product_id": product_id}),
                return_exceptions=True,
            )
            if any(isinstance(item, BaseException) for item in (details, reviews)):
                raise RuntimeError(f"Enrichment failed for product {product_id}")

            features = [
                value
                for value in (
                    details.description,
                    details.brand,
                    details.color,
                    details.quality,
                    details.performance,
                    details.occasion,
                    details.gender,
                )
                if value
            ]
            product = EnrichedProduct(
                id=product_id,
                name=details.name,
                category=details.category,
                price=screening.pricing.final_price,
                original_price=screening.pricing.price,
                discount_percent=screening.pricing.discount_percent,
                availability="In Stock" if screening.inventory.available else "Out of Stock",
                stock_quantity=screening.inventory.stock_quantity,
                rating=reviews.average_rating,
                review_count=len(reviews.reviews),
                sentiment_score=calculate_sentiment(reviews),
                features=features,
                brand=details.brand,
                color=details.color,
                description=details.description,
                relevance_score=screening.search_result.relevance_score,
            )
            product.match_score = score_product(product, requirements)
            return product
        except (httpx.HTTPError, RuntimeError, ValueError) as exc:
            logger.exception("Could not enrich product %s: %s", product_id, exc)
            return None

    async def recommend(
        self,
        query: str,
        requirements: ShoppingRequirements,
        products: list[EnrichedProduct],
    ) -> RecommendationResponse:
        eligible = [
            product
            for product in products
            if product.availability == "In Stock"
            and (requirements.max_price is None or product.price <= requirements.max_price)
            and (requirements.min_price is None or product.price >= requirements.min_price)
        ]
        eligible.sort(key=lambda item: item.match_score, reverse=True)
        top = eligible[: self.settings.shortlist_limit]

        model_recommendations = [
            Recommendation(
                product_id=product.id,
                name=product.name,
                score=product.match_score,
                reasoning=build_reasoning(product, requirements),
            )
            for product in top
        ]

        comparison = [
            ComparisonRow(
                product=product.name,
                price=product.price,
                rating=product.rating,
                reviews=product.review_count,
                availability=product.availability,
                match_score=product.match_score,
            )
            for product in top
        ]

        reasoning_entries = [
            {
                "product_id": item.product_id,
                "name": item.name,
                "reasoning": item.reasoning,
            }
            for item in model_recommendations
        ]

        confidence = 0.0
        if model_recommendations:
            confidence = round(min(0.99, 0.55 + (model_recommendations[0].score / 100) * 0.44), 2)

        return RecommendationResponse(
            customer_query=query,
            identified_requirements=requirements,
            recommended_products=model_recommendations,
            comparison=comparison,
            recommendation_reasoning=reasoning_entries,
            confidence_score=confidence,
        )

    async def _invoke_recommendation(
        self,
        query: str,
        requirements: ShoppingRequirements,
        products: list[EnrichedProduct],
    ) -> RecommendationResponse:
        recommendation_input = {
            "customer_query": query,
            "identified_requirements": requirements,
            "enriched_products": products,
        }
        started = perf_counter()
        try:
            result = await self.recommend(query, requirements, products)
        except Exception as exc:
            _record_execution_event(
                kind="recommendation",
                name="product_ranking",
                call_input=recommendation_input,
                status="error",
                duration_ms=(perf_counter() - started) * 1000,
                error=exc,
            )
            raise

        _record_execution_event(
            kind="recommendation",
            name="product_ranking",
            call_input=recommendation_input,
            call_output=result,
            status="success",
            duration_ms=(perf_counter() - started) * 1000,
        )
        return result

    async def run(self, query: str) -> dict:
        trace: list[dict[str, Any]] = []
        token = _active_execution_trace.set(trace)
        try:
            requirements = await self.identify_requirements(query)
            logger.info("Identified requirements: %s", requirements.model_dump_json())
            plan = self.create_plan(requirements)
            _record_execution_event(
                kind="planner",
                name="deterministic_staged_plan",
                call_input=requirements,
                call_output=plan,
                status="success",
                duration_ms=0,
            )

            search_results = await self.search_products(requirements)
            logger.info("Found %s search candidates", len(search_results))
            eligible_candidates = await self.screen_candidates(search_results, requirements)
            eligible_candidates = eligible_candidates[: self.settings.shortlist_limit]
            logger.info("Shortlisted %s eligible products", len(eligible_candidates))
            enriched = await asyncio.gather(*[
                self.enrich_product(candidate, requirements)
                for candidate in eligible_candidates
            ])
            products = [item for item in enriched if item is not None]
            response = (
                await self._invoke_recommendation(query, requirements, products)
            ).model_dump()
            response["execution_trace"] = trace.copy()
            return response
        except Exception as exc:
            _record_execution_event(
                kind="workflow",
                name="shopping_assistant",
                call_input={"query": query},
                status="error",
                duration_ms=0,
                error=exc,
            )
            raise ShoppingWorkflowError(str(exc), trace.copy()) from exc
        finally:
            _active_execution_trace.reset(token)
