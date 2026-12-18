"""Retrieve the law passages relevant to a question."""
from dataclasses import dataclass

import re

from app.rag.store import get_store

K = 3
MAX_DISTANCE = 0.55  # above this, a passage is considered unrelated
MAX_ARTICLE_PASSAGES = 25


# "L7.1-4", "l 7.1-4", "L7.1.4" -> tous reconnus
ARTICLE_RE = re.compile(
    r"\bL\s?(\d+)\.(\d+)-(\d+)\b",
    re.IGNORECASE
)

@dataclass
class Passage:
    label: str       # e.g. "Loi n° 2017-002, art. L1.2-2, point 8"
    text: str
    distance: float


def make_label(metadata: dict) -> str:
    label = f"{metadata['law']}, art. {metadata.get('article_id') or metadata['article']}"
    if "item" in metadata:
        label += f", point {metadata['item']}"
    elif "part" in metadata:
        label += f", partie {metadata['part']}"
    return label


def extract_article_ids(text: str) -> list[str]:
    """Return normalized ids found in the text, e.g. ['L7.1-4']."""
    ids = [f"L{a}.{b}-{c}" for a, b, c in ARTICLE_RE.findall(text)]
    return list(dict.fromkeys(ids))   # dédoublonne en gardant l'ordre


def _to_passage(text: str, metadata: dict, distance: float) -> Passage:
    body = text.split("\n\n", 1)[-1]
    return Passage(make_label(metadata), body, distance)


def get_by_article(article_ids: list[str]) -> list[Passage]:
    """Exact lookup on metadata: no embedding involved."""
    data = get_store().get(where={"article_id": {"$in": article_ids}})
    rows = list(zip(data["documents"], data["metadatas"]))
    # ordre stable : article, puis point / partie
    rows.sort(key=lambda r: (r[1]["article_id"], r[1].get("item", r[1].get("part", 0))))
    return [_to_passage(t, m, 0.0) for t, m in rows[:MAX_ARTICLE_PASSAGES]]


def retrieve(question: str, k: int = K, max_distance: float = MAX_DISTANCE) -> list[Passage]:
    article_ids = extract_article_ids(question)

    if article_ids:
        passages = get_by_article(article_ids)

        if passages:
            return passages

    results = get_store().similarity_search_with_score(
        question, k=k
    )

    passages = []
    for doc, distance in results:
        if distance > max_distance:
            continue
        # drop the "Loi > Titre > Chapitre > Article" prefix, keep the legal text
        body = doc.page_content.split("\n\n", 1)[-1]
        passages.append(Passage(make_label(doc.metadata), body, distance))
    return passages