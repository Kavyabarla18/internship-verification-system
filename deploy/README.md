# AI-Powered Internship Verification System

A student pastes an internship link and gets a risk verdict with reasons, then asks a multilingual chatbot about fees, eligibility and safety.

## Features
- Website check: fee mentions, pressure wording, domain age, HTTPS and a text model
- ML comparison: Logistic Regression, Random Forest and XGBoost
- Explainable results with the evidence behind each warning
- Agentic chatbot with search over guideline documents (RAG)
- Internship source list stored in SQLite
- JavaScript page rendering with Playwright

## Architecture
Browser → Caddy → FastAPI → checker (rules + ML) / chatbot (LLM + tools) → SQLite and documents

## Run locally
    pip install -r requirements.txt
    python -m playwright install chromium
    cp .env.example .env      # Windows: copy .env.example .env
    python ml/train_ml.py
    python -m uvicorn app.main:app

Add your LLM key to `.env`, then open http://127.0.0.1:8000. Never commit `.env`.

## Deploy with Docker
    docker compose up -d --build

Set `SITE_ADDRESS` in `.env` to your domain for automatic HTTPS, or `:80` for plain HTTP.

## Data
Put training CSVs (`text,label`, or the EMSCAD format) in `data/raw/`. They are not committed.
Without them the model trains on 12 made-up demo rows and its scores are meaningless.

## Limitations
- A verdict is an estimate, not proof that an internship or certificate is genuine.
- Some websites block automated reading.
- Login, application tracking and certificate verification are not built yet.
- Basic rate limiting only; review security before wider use.
