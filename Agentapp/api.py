from contextlib import asynccontextmanager
from typing import AsyncIterator

from fastapi import FastAPI, HTTPException
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field

from agents import ShoppingAssistant, ShoppingWorkflowError
from app_config import get_settings
from logging_config import configure_logging


class RecommendRequest(BaseModel):
    query: str = Field(min_length=3, max_length=1000)


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncIterator[None]:
    configure_logging()
    app.state.assistant = ShoppingAssistant(get_settings())
    yield


app = FastAPI(
    title="Agentic AI Shopping Assistant",
    version="1.0.0",
    lifespan=lifespan,
)


@app.get("/health")
async def health() -> dict:
    return {"status": "ok"}


@app.post("/recommend", response_model=None)
async def recommend(request: RecommendRequest) -> dict | JSONResponse:
    try:
        return await app.state.assistant.run(request.query)
    except ShoppingWorkflowError as exc:
        return JSONResponse(
            status_code=502,
            content={
                "detail": str(exc),
                "execution_trace": exc.execution_trace,
            },
        )
    except Exception as exc:
        raise HTTPException(status_code=502, detail=f"Recommendation workflow failed: {exc}") from exc
