from __future__ import annotations

from typing import Any, Iterable, List

from .config import CHROMA_COLLECTION, CHROMA_PATH, EMBEDDING_MODEL


_EMBEDDER = None


def _get_embedder():
    global _EMBEDDER
    if _EMBEDDER is None:
        try:
            from sentence_transformers import SentenceTransformer
        except ImportError as exc:  # pragma: no cover
            raise RuntimeError(
                "sentence-transformers is required. Install it with: pip install sentence-transformers"
            ) from exc
        _EMBEDDER = SentenceTransformer(EMBEDDING_MODEL)
    return _EMBEDDER


def _get_collection():
    try:
        import chromadb
    except ImportError as exc:  # pragma: no cover
        raise RuntimeError(
            "chromadb is required. Install it with: pip install chromadb"
        ) from exc
    client = chromadb.PersistentClient(path=str(CHROMA_PATH))
    return client.get_or_create_collection(
        name=CHROMA_COLLECTION,
        metadata={"hnsw:space": "cosine"},
    )


def _make_id(row: dict[str, Any]) -> str:
    return f"{row.get('chapter')}:{row.get('verse')}:{row.get('source')}"


def _make_document(row: dict[str, Any]) -> str:
    parts = [
        row.get("sanskrit") or "",
        row.get("translation") or "",
        row.get("commentary") or "",
    ]
    return "\n".join(part for part in parts if part).strip()


def upsert_verses(rows: Iterable[dict[str, Any]]) -> int:
    rows_list = list(rows)
    if not rows_list:
        return 0
    collection = _get_collection()
    embedder = _get_embedder()

    documents: List[str] = []
    metadatas: List[dict[str, Any]] = []
    ids: List[str] = []
    for row in rows_list:
        document = _make_document(row)
        if not document:
            continue
        documents.append(document)
        metadatas.append(
            {
                "chapter": row.get("chapter"),
                "verse": row.get("verse"),
                "source": row.get("source"),
                "source_url": row.get("source_url"),
                "license": row.get("license"),
            }
        )
        ids.append(_make_id(row))

    if not documents:
        return 0

    embeddings = embedder.encode(documents, convert_to_numpy=True).tolist()
    collection.upsert(ids=ids, documents=documents, metadatas=metadatas, embeddings=embeddings)
    return len(documents)


def query(
    query_text: str,
    *,
    n_results: int,
    min_score: float,
) -> List[dict[str, Any]]:
    collection = _get_collection()
    embedder = _get_embedder()
    query_embedding = embedder.encode([query_text], convert_to_numpy=True).tolist()
    results = collection.query(
        query_embeddings=query_embedding,
        n_results=n_results,
        include=["documents", "metadatas", "distances"],
    )
    documents = results.get("documents", [[]])[0]
    metadatas = results.get("metadatas", [[]])[0]
    distances = results.get("distances", [[]])[0]
    passages = []
    for doc, meta, dist in zip(documents, metadatas, distances):
        score = 1.0 - float(dist)
        if score < min_score:
            continue
        passages.append(
            {
                "text": doc,
                "score": score,
                "chapter": meta.get("chapter"),
                "verse": meta.get("verse"),
                "source": meta.get("source"),
                "source_url": meta.get("source_url"),
                "license": meta.get("license"),
            }
        )
    return passages
