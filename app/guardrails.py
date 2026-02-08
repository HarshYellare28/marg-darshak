from __future__ import annotations

import re
from typing import Dict, Iterable, List, Tuple

from .config import MIN_GROUNDED_OVERLAP
from .retriever import tokenize


CITATION_RE = re.compile(r"\[(C\d+(?:\s*,\s*C\d+)*)\]")
SENTENCE_RE = re.compile(r"[^.!?]+[.!?]?")


def _extract_citation_ids(text: str) -> List[str]:
    ids: List[str] = []
    for match in CITATION_RE.findall(text):
        parts = [part.strip() for part in match.split(",")]
        ids.extend(parts)
    return ids


def _sentence_tokens(text: str) -> set[str]:
    return set(tokenize(text))


def _overlap_score(tokens: set[str], passage_tokens: set[str]) -> float:
    if not tokens:
        return 0.0
    overlap = tokens.intersection(passage_tokens)
    return len(overlap) / len(tokens)


def validate_answer(
    answer: str,
    *,
    citation_map: Dict[str, str],
) -> Tuple[bool, str]:
    allowed = set(citation_map.keys())
    if not answer.strip():
        return False, "empty_answer"

    sentences = [s.strip() for s in SENTENCE_RE.findall(answer) if s.strip()]
    if not sentences:
        return False, "no_sentences"

    passage_tokens = {
        cid: set(tokenize(text)) for cid, text in citation_map.items()
    }

    for sentence in sentences:
        ids = _extract_citation_ids(sentence)
        if not ids:
            return False, "missing_citation"
        if any(cid not in allowed for cid in ids):
            return False, "unknown_citation"

        if MIN_GROUNDED_OVERLAP > 0:
            tokens = _sentence_tokens(sentence)
            best = 0.0
            for cid in ids:
                best = max(best, _overlap_score(tokens, passage_tokens.get(cid, set())))
            if best < MIN_GROUNDED_OVERLAP:
                return False, "low_grounding_overlap"

    return True, "ok"
