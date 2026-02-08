# Bhagavad Gita API (MVP)

This is a minimal backend for:
- Quote of the Day (with explanation) sourced from your authenticated corpus
- Ask a question and get a source-only answer
- Text-to-speech output via Sarvam AI
- Daily notification job stub

## 1) Configure
Set the Sarvam key:

```powershell
$env:SARVAM_API_KEY="your_key_here"
```

Optional config:
```powershell
$env:GITA_DB_PATH="C:\path\to\app.db"
$env:GITA_JSON_PATH="C:\path\to\gita_source.json"
$env:CHROMA_PATH="C:\path\to\chroma"
$env:CHROMA_COLLECTION="gita_verses"
$env:EMBEDDING_MODEL="sentence-transformers/all-MiniLM-L6-v2"
$env:TTS_LANGUAGE="en-IN"
$env:TTS_MODEL="bulbul:v3"
$env:TTS_SPEAKER="Shubh"
$env:LLM_PROVIDER="sarvam"
$env:SARVAM_LLM_MODEL="sarvam-m"
$env:LLM_API_URL="https://your-llm-endpoint/v1/chat/completions"
$env:LLM_API_KEY="your_llm_key"
$env:LLM_MODEL="your-model-name"
$env:MIN_GROUNDED_OVERLAP="0.12"
```

## 2) Load sources
Update `bg-ai/data/gita_source.json` with your licensed/approved text.

Seed the DB:
```powershell
python bg-ai/scripts/seed_db.py --path bg-ai/data/gita_source.json
```

Build the vector index:
```powershell
python bg-ai/scripts/build_index.py
```

## 3) Run the API
```powershell
python -m pip install -r bg-ai/requirements.txt
uvicorn app.main:app --reload --app-dir bg-ai
```

Endpoints:
- `GET /quote-of-day`
- `GET /quote-of-day/audio`
- `POST /ask`
- `POST /ask/audio`

`POST /ask` uses:
- Vector search (Chroma) if available
- Strict citations + grounding validation

## 4) Daily notifications
Run daily via Task Scheduler or cron:
```powershell
python bg-ai/scripts/send_daily_notifications.py
```

Replace the stub in `bg-ai/app/notification_service.py` with your provider
(Firebase, Twilio, SMTP, etc).
