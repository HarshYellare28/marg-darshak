from __future__ import annotations

import re
from typing import Iterable, List


WORD_RE = re.compile(r"[a-zA-Z0-9']+")


def tokenize(text: str) -> List[str]:
    return WORD_RE.findall(text.lower())


def _score(query_tokens: set[str], doc_tokens: set[str]) -> float:
    if not query_tokens or not doc_tokens:
        return 0.0
    overlap = query_tokens.intersection(doc_tokens)
    return len(overlap) / max(len(query_tokens), 1)


def build_index(rows: Iterable[dict]) -> List[dict]:
    verses = []
    for row in rows:
        combined = " ".join(
            part
            for part in [
                row.get("sanskrit", ""),
                row.get("translation", ""),
                row.get("commentary", ""),
            ]
            if part
        )
        tokens = set(tokenize(combined))
        verse = dict(row)
        verse["tokens"] = tokens
        verses.append(verse)
    return verses


def search(
    query: str,
    verses: List[dict],
    *,
    min_score: float,
    max_passages: int,
) -> List[dict]:
    query_tokens = set(tokenize(query))
    scored = []
    for verse in verses:
        score = _score(query_tokens, verse.get("tokens", set()))
        if score >= min_score:
            scored.append((score, verse))
    scored.sort(key=lambda item: item[0], reverse=True)
    return [verse for _, verse in scored[:max_passages]]
