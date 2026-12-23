import glob, re
from sklearn.feature_extraction.text import TfidfVectorizer

CHUNKS = []
for path in glob.glob("knowledge/*.md"):
    head, _, body = open(path, encoding="utf-8").read().partition("\n---\n")
    for i in range(0, len(body), 700):
        CHUNKS.append({"source": head.strip(), "text": body[i:i + 900]})
if CHUNKS:
    VEC = TfidfVectorizer(stop_words="english", sublinear_tf=True)
    MATRIX = VEC.fit_transform(c["text"] for c in CHUNKS)

def search(query):
    if not CHUNKS:
        return []
    scores = (MATRIX @ VEC.transform([query]).T).toarray().ravel()
    return [CHUNKS[i] for i in scores.argsort()[::-1][:3] if scores[i] > 0.08]
