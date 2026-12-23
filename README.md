# Internship Check

## Run
1. `python -m venv venv` then activate it
2. `pip install -r requirements.txt`
3. Copy `.env.example` to `.env` and add your API key
4. `python ml/train_ml.py`
5. `uvicorn app.main:app --reload` and open http://127.0.0.1:8000

## Deep learning (GPU or Google Colab advised)
`pip install -r requirements-dl.txt` then `python ml/train_dl.py data/your_data.csv`.
The app uses `models/muril` when present. The Dockerfile deploys the ML model only.

## Data
CSV columns: `text,label` (1 = fake, 0 = genuine). `sample.csv` is made-up demo data only.
Collect at least several hundred real, reviewed examples before reporting accuracy.

## Deploy
Push to GitHub, create a Docker web service on Render, and set `ANTHROPIC_API_KEY`.

## Before public use
Add rate limiting, sandbox the fetcher against DNS rebinding, and fill `last_checked` in `internships.csv`.

## Combined dataset and RAG
- Put your CSVs in `data/raw/` (`text,label` or the EMSCAD format), then run `python ml/train_ml.py`. Scores go to `models/report.json`.
- Add official links to `knowledge/sources.txt`, run `python -m ml.ingest`, and restart the app.
- Edit `data/internships.csv`; set `deadline` as YYYY-MM-DD and fill `last_checked` after checking the official page.
- For the Docker build, your data must be in the build context and Git, so review privacy and licence terms first.
