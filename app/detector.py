import os, re
import joblib, pandas as pd
from .db import rows
from .features import collect

SITES = pd.DataFrame(rows())
DL = ML = None
if os.path.isdir("models/muril"):
    from transformers import pipeline
    DL = pipeline("text-classification", model="models/muril")
elif os.path.exists("models/ml.joblib"):
    ML = joblib.load("models/ml.joblib")

def model_probability(text):
    if DL:
        r = DL(text[:2000], truncation=True, max_length=256)[0]
        return r["score"] if r["label"] == "LABEL_1" else 1 - r["score"]
    return float(ML.predict_proba([text])[0][1]) if ML else None

def key_sentences(text, base):
    """Which sentences raise the model score most? (remove one, score again)"""
    parts = [s for s in re.split(r"(?<=[.!?।])\s+", text) if len(s) > 20][:30]
    drops = sorted(((base - model_probability(text.replace(s, " ")), s) for s in parts), reverse=True)
    return [s[:160] for d, s in drops[:2] if d > 0.01]

RULES = [
    (25, "It promises guaranteed selection or placement", r"guaranteed (selection|internship|job)|100% placement"),
    (10, "It pressures you to act fast", r"limited seats|pay now|hurry"),
    (15, "It asks you to use a personal email or chat app", r"@(gmail|yahoo)\.com|whatsapp|telegram"),
]

def check(url):
    if "://" not in url:
        url = "https://" + url
    d = collect(url)
    text, score, reasons = d["text"], 0, []
    def flag(points, why, evidence=""):
        nonlocal score
        score += points
        reasons.append(f"{why} (+{points} risk)." + (f' Found: "{evidence.strip()}"' if evidence else ""))
    trusted = any(d["host"] == x or d["host"].endswith("." + x) for x in SITES.domain)
    if d["fees"]: flag(45, "It mentions a fee or deposit", d["fees"][0])
    for points, why, pattern in RULES:
        m = re.search(pattern, text, re.I)
        if m: flag(points, why, text[max(0, m.start() - 40):m.end() + 40])
    if d["age"] is not None and d["age"] < 180: flag(25, f"The domain is only {d['age']} days old")
    if not d["https"]: flag(10, "The connection has no HTTPS")
    p = None if trusted or len(text) < 200 else model_probability(text)
    if p is not None:
        points = round(30 * p)
        score += points
        if p > 0.5:
            reasons.append(f"The text model rates it {p:.0%} similar to fake listings (+{points} risk).")
            reasons += [f'Sentence that influenced the model: "{s}"' for s in key_sentences(text, p)]
    if trusted and len(text) < 200:
        verdict, reasons = "Official domain, fees not checked", [f"{d['host']} is an official domain, but the page text could not be read."]
    elif trusted and not d["fees"]:
        verdict, reasons = "Likely genuine", [f"{d['host']} is on our official domain list."]
    elif len(text) < 200:
        verdict = "Could not verify"
        reasons.append("Too little page text could be read.")
    else:
        verdict = "Likely fake" if score >= 60 else "Suspicious" if score >= 30 else "Likely genuine"
    return {"verdict": verdict, "risk": min(score, 100), "reasons": reasons or ["No major warning signs found."],
            "fee_text": [], "pages_checked": d["pages"]}
