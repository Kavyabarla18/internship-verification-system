"""Public entry point: the app plus a simple per-visitor rate limit."""
import time
from collections import defaultdict, deque
from fastapi import Request
from fastapi.responses import JSONResponse
from .main import app

hits = defaultdict(deque)

@app.middleware("http")
async def rate_limit(request: Request, call_next):
    if request.method == "POST":
        now, q = time.time(), hits[request.client.host]
        while q and now - q[0] > 60:
            q.popleft()
        if len(q) >= 10:
            return JSONResponse({"detail": "Too many requests. Please wait a minute."}, 429)
        q.append(now)
    return await call_next(request)
