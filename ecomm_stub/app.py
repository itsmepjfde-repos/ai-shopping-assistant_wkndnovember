from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import JSONResponse

from routes.inventory import router as inventory_router
from routes.pricing import router as pricing_router
from routes.products import router as products_router
from routes.reviews import router as reviews_router


app = FastAPI(
    title="Shopping Assistant Mock API",
    description="A lightweight FastAPI backend for shopping assistant development and demos.",
    version="1.0.0",
)


@app.exception_handler(HTTPException)
async def http_exception_handler(request: Request, exc: HTTPException) -> JSONResponse:
    del request
    return JSONResponse(
        status_code=exc.status_code,
        content={"error": exc.detail, "status_code": exc.status_code},
    )


app.include_router(products_router)
app.include_router(pricing_router)
app.include_router(inventory_router)
app.include_router(reviews_router)
