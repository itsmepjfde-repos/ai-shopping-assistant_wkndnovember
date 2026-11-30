import asyncio
from unittest.mock import AsyncMock

from agents import ShoppingAssistant, _active_execution_trace
from models import RecommendationResponse, ShoppingRequirements


class FakeRunnable:
    async def ainvoke(self, call_input):
        return {"category": "jeans", "colour": "black"}


class FakeTool:
    async def ainvoke(self, call_input):
        return [{"product_id": 1, "name": "Black Jeans"}]


def test_llm_chain_trace_records_input_and_output():
    async def run():
        assistant = object.__new__(ShoppingAssistant)
        trace = []
        token = _active_execution_trace.set(trace)
        try:
            result = await assistant._invoke_llm_chain(
                "intent_extraction",
                FakeRunnable(),
                {"query": "black jeans"},
            )
        finally:
            _active_execution_trace.reset(token)

        assert result == {"category": "jeans", "colour": "black"}
        assert trace[0]["kind"] == "llm"
        assert trace[0]["input"] == {"query": "black jeans"}
        assert trace[0]["output"] == {"category": "jeans", "colour": "black"}
        assert trace[0]["status"] == "success"

    asyncio.run(run())


def test_tool_trace_records_input_and_output():
    async def run():
        assistant = object.__new__(ShoppingAssistant)
        assistant.tools = {"product_search": FakeTool()}
        trace = []
        token = _active_execution_trace.set(trace)
        try:
            result = await assistant._invoke_tool(
                "product_search",
                {"query": "black jeans"},
            )
        finally:
            _active_execution_trace.reset(token)

        assert result == [{"product_id": 1, "name": "Black Jeans"}]
        assert trace[0]["kind"] == "tool"
        assert trace[0]["input"] == {"query": "black jeans"}
        assert trace[0]["output"] == [{"product_id": 1, "name": "Black Jeans"}]
        assert trace[0]["status"] == "success"

    asyncio.run(run())


def test_recommendation_trace_records_input_and_output():
    async def run():
        assistant = object.__new__(ShoppingAssistant)
        expected = RecommendationResponse(
            customer_query="black jeans under 2000",
            identified_requirements=ShoppingRequirements(
                category="jeans",
                colour="black",
                max_price=2000,
            ),
            recommended_products=[],
            comparison=[],
            recommendation_reasoning=[],
            confidence_score=0,
        )
        assistant.recommend = AsyncMock(return_value=expected)
        requirements = expected.identified_requirements
        trace = []
        token = _active_execution_trace.set(trace)
        try:
            result = await assistant._invoke_recommendation(
                expected.customer_query,
                requirements,
                [],
            )
        finally:
            _active_execution_trace.reset(token)

        assert result == expected
        assert trace[0]["kind"] == "recommendation"
        assert trace[0]["name"] == "product_ranking"
        assert trace[0]["input"]["customer_query"] == "black jeans under 2000"
        assert trace[0]["input"]["identified_requirements"]["max_price"] == 2000
        assert trace[0]["input"]["enriched_products"] == []
        assert trace[0]["output"]["recommended_products"] == []
        assert trace[0]["status"] == "success"

    asyncio.run(run())
