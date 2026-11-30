# Shopping Assistant Mock API

A lightweight FastAPI mock backend for developing and demonstrating shopping assistant agents.

## Requirements

- Python 3.11+

## Setup

```bash
cd ecommerce_langchain/ecomm_stub
python -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python utils/data_generator.py
uvicorn app:app --reload
```

Open `http://127.0.0.1:8000/docs` for Swagger UI.

## Regenerate mock data

```bash
python utils/data_generator.py
```

The data generator uses a fixed seed, so it produces the same datasets on every run.

## API summary

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/products?q=black jeans` | Intelligent product search |
| GET | `/products` | List all products |
| GET | `/products/{product_id}` | Product details |
| GET | `/pricing/{product_id}` | Price and discount |
| GET | `/inventory/{product_id}` | Stock availability |
| GET | `/reviews/{product_id}` | Rating and top reviews |

## Sample requests and responses

### Search products

Request:

```http
GET /products?q=black jeans
```

Response:

```json
[
  {
    "product_id": 1,
    "name": "Classic Black Slim Jeans",
    "category": "Fashion",
    "relevance_score": 100.0
  }
]
```

Searches with no matches return an empty list with HTTP 200.

### Product details

Request:

```http
GET /products/1
```

Response:

```json
{
  "product_id": 1,
  "name": "Classic Black Slim Jeans",
  "description": "Slim-fit black jeans with stretch denim and a clean everyday finish.",
  "category": "Fashion",
  "brand": "DenimCo",
  "color": "Black",
  "quality": "Premium",
  "performance": "Comfort stretch",
  "occasion": "Casual",
  "gender": "Men"
}
```

### Pricing

Request:

```http
GET /pricing/1
```

Response:

```json
{
  "product_id": 1,
  "price": 2558.56,
  "discount_percent": 16,
  "final_price": 2149.19
}
```

### Inventory

Request:

```http
GET /inventory/1
```

Response:

```json
{
  "product_id": 1,
  "stock_quantity": 131,
  "available": true
}
```

### Reviews

Request:

```http
GET /reviews/17
```

Response:

```json
{
  "product_id": 17,
  "average_rating": 5.0,
  "reviews": [
    {
      "reviewer_name": "Customer 1",
      "rating": 5,
      "review_text": "Excellent quality and it works exactly as described."
    }
  ]
}
```
