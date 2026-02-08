from __future__ import annotations

import os
from pathlib import Path


BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"

DB_PATH = Path(os.getenv("GITA_DB_PATH", str(DATA_DIR / "app.db")))
GITA_JSON_PATH = Path(os.getenv("GITA_JSON_PATH", str(DATA_DIR / "gita_source.json")))
CHROMA_PATH = Path(os.getenv("CHROMA_PATH", str(DATA_DIR / "chroma")))
CHROMA_COLLECTION = os.getenv("CHROMA_COLLECTION", "gita_verses")
EMBEDDING_MODEL = os.getenv("EMBEDDING_MODEL", "sentence-transformers/all-MiniLM-L6-v2")

SARVAM_API_KEY = os.getenv("SARVAM_API_KEY", "")
TTS_LANGUAGE = os.getenv("TTS_LANGUAGE", "en-IN")
TTS_MODEL = os.getenv("TTS_MODEL", "bulbul:v3")
TTS_SPEAKER = os.getenv("TTS_SPEAKER", "Shubh")
TTS_MAX_CHARS = int(os.getenv("TTS_MAX_CHARS", "2400"))

MIN_RETRIEVAL_SCORE = float(os.getenv("MIN_RETRIEVAL_SCORE", "0.18"))
MAX_PASSAGES = int(os.getenv("MAX_PASSAGES", "3"))
MIN_GROUNDED_OVERLAP = float(os.getenv("MIN_GROUNDED_OVERLAP", "0.12"))

LLM_API_URL = os.getenv("LLM_API_URL", "")
LLM_API_KEY = os.getenv("LLM_API_KEY", "")
LLM_MODEL = os.getenv("LLM_MODEL", "default")
LLM_TEMPERATURE = float(os.getenv("LLM_TEMPERATURE", "0.2"))
LLM_PROVIDER = os.getenv("LLM_PROVIDER", "sarvam")
SARVAM_LLM_MODEL = os.getenv("SARVAM_LLM_MODEL", "sarvam-m")
