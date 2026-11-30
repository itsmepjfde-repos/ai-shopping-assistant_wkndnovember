import json
import re
from pathlib import Path
from typing import Iterable

from rapidfuzz import fuzz

DATA_DIR = Path(__file__).resolve().parents[1] / "data"
SEARCH_STOP_WORDS = {
    "a",
    "all",
    "am",
    "an",
    "and",
    "are",
    "at",
    "available",
    "availability",
    "above",
    "below",
    "budget",
    "find",
    "for",
    "i",
    "if",
    "in",
    "is",
    "least",
    "less",
    "looking",
    "maximum",
    "me",
    "my",
    "need",
    "of",
    "only",
    "on",
    "please",
    "price",
    "priced",
    "show",
    "stock",
    "than",
    "that",
    "the",
    "to",
    "under",
    "up",
    "want",
    "with",
}


def load_synonyms() -> dict[str, list[str]]:
    with (DATA_DIR / "synonyms.json").open("r", encoding="utf-8") as file:
        return json.load(file)


def expand_search_terms(query: str) -> set[str]:
    terms = {query.lower().strip()}
    synonyms = load_synonyms()
    for key, values in synonyms.items():
        if query.lower().strip() in {key.lower(), *(value.lower() for value in values)}:
            terms.add(key.lower())
            terms.update(value.lower() for value in values)
    return terms


def calculate_relevance(query: str, searchable_text: str) -> float:
    query_terms = expand_search_terms(query)
    text = re.sub(r"[-_]+", " ", searchable_text.casefold())
    for term in query_terms:
        normalized_term = re.sub(r"[-_]+", " ", term.casefold()).strip()
        if normalized_term and re.search(rf"\b{re.escape(normalized_term)}\b", text):
            return 100.0

    query_words = [
        word
        for word in re.findall(r"[a-z0-9]+", re.sub(r"'s\b", "", query.casefold()))
        if word not in SEARCH_STOP_WORDS and not (word.isdigit() and len(word) > 3)
    ]
    if not query_words:
        return 0.0

    text_words = set(re.findall(r"[a-z0-9]+", text))
    scores: list[float] = []
    for query_word in query_words:
        if query_word in text_words:
            scores.append(100.0)
            continue

        score = max(
            (float(fuzz.ratio(query_word, text_word)) for text_word in text_words),
            default=0.0,
        )
        if score < 85:
            return 0.0
        scores.append(score)
    return round(sum(scores) / len(scores), 2)


def product_search_text(product: dict[str, object]) -> str:
    tags = product.get("tags", [])
    tag_text = " ".join(str(tag) for tag in tags) if isinstance(tags, Iterable) else ""
    return " ".join(
        str(product.get(field, ""))
        for field in (
            "name",
            "description",
            "category",
            "brand",
            "color",
            "quality",
            "performance",
            "occasion",
            "gender",
        )
    ) + f" {tag_text}"
