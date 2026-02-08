from __future__ import annotations

import datetime as dt
from typing import Any, List

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

from .answerer import answer_with_citations
from .config import MAX_PASSAGES, MIN_RETRIEVAL_SCORE
from .db import connect, init_db
from .quote_service import get_or_create_quote_of_day
from .retriever import build_index, search
from .tts import synthesize
from .vector_store import query as vector_query


app = FastAPI(title="Bhagavad Gita API")
VERSE_CACHE: List[dict[str, Any]] = []


def _load_verses() -> None:
    global VERSE_CACHE
    with connect() as conn:
        rows = conn.execute(
            """
            SELECT id, chapter, verse, sanskrit, translation, commentary,
                   source, source_url, license
            FROM verses
            """
        ).fetchall()
        VERSE_CACHE = build_index([dict(row) for row in rows])


def _to_passages(rows: List[dict[str, Any]]) -> List[dict[str, Any]]:
    passages = []
    for verse in rows:
        text = "\n".join(
            part
            for part in [
                verse.get("sanskrit") or "",
                verse.get("translation") or "",
                verse.get("commentary") or "",
            ]
            if part
        ).strip()
        passages.append(
            {
                "text": text,
                "chapter": verse.get("chapter"),
                "verse": verse.get("verse"),
                "source": verse.get("source"),
                "source_url": verse.get("source_url"),
                "license": verse.get("license"),
            }
        )
    return passages


@app.on_event("startup")
def _startup() -> None:
    with connect() as conn:
        init_db(conn)
    _load_verses()


@app.get("/health")
def health() -> dict:
    return {"status": "ok"}


@app.get("/quote-of-day")
def quote_of_day(date: str | None = None) -> dict:
    with connect() as conn:
        verse = get_or_create_quote_of_day(conn, date)
    return {
        "date": date or dt.date.today().isoformat(),
        "verse": dict(verse),
    }


@app.get("/quote-of-day/audio")
def quote_of_day_audio(date: str | None = None) -> dict:
    with connect() as conn:
        verse = get_or_create_quote_of_day(conn, date)
    text = f"{verse['translation']}\n{verse['commentary'] or ''}".strip()
    audio = synthesize(text)
    return {
        "date": date or dt.date.today().isoformat(),
        "verse": dict(verse),
        "audio": audio,
    }


class AskRequest(BaseModel):
    question: str = Field(..., min_length=3)
    min_score: float | None = None
    max_passages: int | None = None


@app.post("/ask")
def ask(req: AskRequest) -> dict:
    if not VERSE_CACHE:
        raise HTTPException(status_code=400, detail="No sources loaded.")

    min_score = req.min_score if req.min_score is not None else MIN_RETRIEVAL_SCORE
    max_passages = req.max_passages if req.max_passages is not None else MAX_PASSAGES

    retrieval_mode = "vector"
    try:
        passages = vector_query(
            req.question,
            n_results=max_passages,
            min_score=min_score,
        )
    except RuntimeError:
        retrieval_mode = "lexical"
        passages = search(
            req.question,
            VERSE_CACHE,
            min_score=min_score,
            max_passages=max_passages,
        )
        passages = _to_passages(passages)

    if not passages:
        return {
            "answer": "I couldn't find a relevant passage in the provided sources. "
            "Please rephrase or add more sources.",
            "citations": [],
            "guardrail": {"validated": False, "reason": "no_passages"},
            "retrieval": retrieval_mode,
        }

    try:
        answer, citations, guardrail = answer_with_citations(req.question, passages)
    except RuntimeError as exc:
        raise HTTPException(status_code=500, detail=str(exc)) from exc

    return {
        "answer": answer,
        "citations": citations,
        "guardrail": guardrail,
        "retrieval": retrieval_mode,
    }


@app.post("/ask/audio")
def ask_audio(req: AskRequest) -> dict:
    result = ask(req)
    audio = synthesize(result["answer"])
    return {
        "answer": result["answer"],
        "citations": result["citations"],
        "audio": audio,
    }


class UserCreateRequest(BaseModel):
    email: str
    timezone: str | None = None
    language: str | None = None
    notifications_enabled: bool = False


@app.post("/users")
def create_user(req: UserCreateRequest) -> dict:
    with connect() as conn:
        cursor = conn.cursor()
        cursor.execute(
            """
            INSERT INTO users (email, timezone, language, notifications_enabled)
            VALUES (?, ?, ?, ?)
            """,
            (
                req.email,
                req.timezone,
                req.language,
                1 if req.notifications_enabled else 0,
            ),
        )
        conn.commit()
        return {"id": cursor.lastrowid}


@app.post("/admin/reload")
def reload_sources() -> dict:
    _load_verses()
    return {"loaded": len(VERSE_CACHE)}
