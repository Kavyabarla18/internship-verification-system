import glob, json, joblib, pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import classification_report
from sklearn.model_selection import StratifiedKFold, cross_val_score, train_test_split
from sklearn.pipeline import make_pipeline
from xgboost import XGBClassifier

def load(path):
    df = pd.read_csv(path)
    if "fraudulent" in df:  # EMSCAD (Kaggle fake job postings)
        cols = ["title", "company_profile", "description", "requirements", "benefits"]
        df = pd.DataFrame({"text": df[cols].fillna("").agg(" ".join, axis=1), "label": df.fraudulent})
    return df[["text", "label"]]

# every CSV in data/raw is combined; the demo file is used only if there are none
files = glob.glob("data/raw/*.csv") or ["data/sample.csv"]
df = pd.concat(map(load, files)).dropna()
df["text"] = df.text.str.split().str.join(" ").str[:5000]
df = df.drop_duplicates("text")
print(f"Files: {files}\nRows: {len(df)}\n{df.label.value_counts()}")

a, b, ya, yb = train_test_split(df.text, df.label.astype(int), test_size=0.2, stratify=df.label, random_state=42)
ratio = (ya == 0).sum() / max((ya == 1).sum(), 1)
models = {
    "logistic_regression": LogisticRegression(max_iter=1000, class_weight="balanced"),
    "random_forest": RandomForestClassifier(n_estimators=200, class_weight="balanced", random_state=42, n_jobs=-1),
    "xgboost": XGBClassifier(n_estimators=300, max_depth=6, learning_rate=0.1, scale_pos_weight=ratio),
}
cv = StratifiedKFold(min(5, int(ya.value_counts().min())), shuffle=True, random_state=42)
scores, pipes = {}, {}
for name, clf in models.items():
    pipes[name] = make_pipeline(TfidfVectorizer(analyzer="char_wb", ngram_range=(3, 5), max_features=50000,
                                                sublinear_tf=True), clf)
    scores[name] = float(cross_val_score(pipes[name], a, ya, cv=cv, scoring="f1").mean())
    print(name, "cross-validation F1:", round(scores[name], 3))

best = max(scores, key=scores.get)
model = pipes[best].fit(a, ya)
print("Best:", best)
print(classification_report(yb, model.predict(b), zero_division=0))
joblib.dump(model, "models/ml.joblib")
json.dump({"best": best, "cv_f1": scores, "rows": len(df), "files": files}, open("models/report.json", "w"), indent=2)
