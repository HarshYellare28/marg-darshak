from __future__ import annotations

from typing import Any, Dict, List, Tuple

from .guardrails import validate_answer
from .llm import chat


def _build_context(passages: List[dict[str, Any]]) -> tuple[str, Dict[str, str], List[dict]]:
    lines: List[str] = []
    citation_map: Dict[str, str] = {}
    citations: List[dict] = []
    for idx, passage in enumerate(passages, start=1):
        cid = f"C{idx}"
        header = f"[{cid}] Chapter {passage.get('chapter')}, Verse {passage.get('verse')}"
        body = passage.get("text") or ""
        lines.append(f"{header}\n{body}")
        citation_map[cid] = body
        citations.append(
            {
                "id": cid,
                "chapter": passage.get("chapter"),
                "verse": passage.get("verse"),
                "source": passage.get("source"),
                "source_url": passage.get("source_url"),
                "license": passage.get("license"),
            }
        )
    return "\n\n".join(lines), citation_map, citations


def _fallback_answer(passages: List[dict[str, Any]]) -> str:
    lines = [
        "I couldn't produce a grounded answer from the provided sources. Here are the closest passages:"
    ]
    for idx, passage in enumerate(passages, start=1):
        lines.append(
            f"[C{idx}] Chapter {passage.get('chapter')}, Verse {passage.get('verse')}: {passage.get('text')}"
        )
    return "\n".join(lines)


def answer_with_citations(
    question: str,
    passages: List[dict[str, Any]],
) -> tuple[str, List[dict], Dict[str, str]]:
    context, citation_map, citations = _build_context(passages)
    system = (
        "You are a Bhagavad Gita assistant. You must answer ONLY using the provided passages. "
        "If the passages do not contain the answer, say you don't know. "
        "Every sentence MUST include at least one citation tag like [C1]."
    )
    user = (
        f"Question: {question}\n\n"
        f"Passages:\n{context}\n\n"
        "Answer the question in a conversational tone, but remain grounded. "
        "Do not add facts not present in the passages."
    )
    answer = chat(
        [
            {"role": "system", "content": system},
            {"role": "user", "content": user},
        ]
    )
    valid, reason = validate_answer(answer, citation_map=citation_map)
    if not valid:
        return _fallback_answer(passages), citations, {"validated": False, "reason": reason}
    return answer, citations, {"validated": True, "reason": "ok"}
