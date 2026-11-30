import logging
from urllib.parse import quote

from langchain_core.tools import BaseTool
from pydantic import BaseModel, Field

from models import (
    InventoryInfo,
    PricingInfo,
    ProductDetails,
    ReviewsInfo,
    SearchResult,
)
from services import EcommerceAPIClient

logger = logging.getLogger(__name__)


class ProductSearchInput(BaseModel):
    query: str = Field(min_length=1, description="Natural-language product search query")


class ProductSearchTool(BaseTool):
    name: str = "product_search"
    description: str = "Search products by category, colour, brand, or attributes."
    args_schema: type[BaseModel] = ProductSearchInput
    client: EcommerceAPIClient

    async def _arun(self, query: str) -> list[SearchResult]:
        logger.info("Searching products: %s", query)
        data = await self.client.get_json_list(f"/products?q={quote(query, safe='')}")
        return [SearchResult.model_validate(item) for item in data]

    def _run(self, query: str) -> list[SearchResult]:
        raise RuntimeError("Use the async product_search tool")


class ProductIdInput(BaseModel):
    product_id: int = Field(gt=0)


class ProductDetailsTool(BaseTool):
    name: str = "product_details"
    description: str = "Get metadata and features for a product."
    args_schema: type[BaseModel] = ProductIdInput
    client: EcommerceAPIClient

    async def _arun(self, product_id: int) -> ProductDetails:
        data = await self.client.get_json(f"/products/{product_id}")
        return ProductDetails.model_validate(data)

    def _run(self, product_id: int) -> ProductDetails:
        raise RuntimeError("Use the async product_details tool")


class PricingTool(BaseTool):
    name: str = "pricing"
    description: str = "Get original price, discount, and final price."
    args_schema: type[BaseModel] = ProductIdInput
    client: EcommerceAPIClient

    async def _arun(self, product_id: int) -> PricingInfo:
        data = await self.client.get_json(f"/pricing/{product_id}")
        return PricingInfo.model_validate(data)

    def _run(self, product_id: int) -> PricingInfo:
        raise RuntimeError("Use the async pricing tool")


class InventoryTool(BaseTool):
    name: str = "inventory"
    description: str = "Get stock quantity and availability."
    args_schema: type[BaseModel] = ProductIdInput
    client: EcommerceAPIClient

    async def _arun(self, product_id: int) -> InventoryInfo:
        data = await self.client.get_json(f"/inventory/{product_id}")
        return InventoryInfo.model_validate(data)

    def _run(self, product_id: int) -> InventoryInfo:
        raise RuntimeError("Use the async inventory tool")


class ReviewsTool(BaseTool):
    name: str = "reviews"
    description: str = "Get average rating, review count, and review text."
    args_schema: type[BaseModel] = ProductIdInput
    client: EcommerceAPIClient

    async def _arun(self, product_id: int) -> ReviewsInfo:
        data = await self.client.get_json(f"/reviews/{product_id}")
        return ReviewsInfo.model_validate(data)

    def _run(self, product_id: int) -> ReviewsInfo:
        raise RuntimeError("Use the async reviews tool")


def build_tools(client: EcommerceAPIClient) -> list[BaseTool]:
    return [
        ProductSearchTool(client=client),
        ProductDetailsTool(client=client),
        PricingTool(client=client),
        InventoryTool(client=client),
        ReviewsTool(client=client),
    ]
