from fastapi.testclient import TestClient

from app import app
from routes import products as products_route
from services.product_service import ProductService


def test_birthday_gift_for_girlfriend_matches_all_relevant_products():
    service = ProductService()
    expected_ids = [9, 10, 11, 12, 14, 15]

    assert [
        item["product_id"]
        for item in service.search("birthday gift girlfriend")
    ] == expected_ids
    assert [
        item["product_id"]
        for item in service.search("a birthday gift for my girlfriend")
    ] == expected_ids


def test_synonym_and_typo_searches_still_match():
    service = ProductService()

    assert [item["product_id"] for item in service.search("trainers")] == [27]
    assert [
        item["product_id"]
        for item in service.search("computer")
    ] == list(range(17, 27))
    assert [item["product_id"] for item in service.search("cofee maker")] == [30]


def test_possessive_search_finds_out_of_stock_product_for_screening():
    service = ProductService()

    assert [
        item["product_id"]
        for item in service.search(
            "women's high-rise black jeans, only show if available"
        )
    ] == [2]


def test_search_with_no_matches_returns_empty_list(monkeypatch):
    monkeypatch.setattr(products_route.service, "search", lambda _: [])

    with TestClient(app) as client:
        response = client.get("/products", params={"q": "unavailable product"})

    assert response.status_code == 200
    assert response.json() == []
