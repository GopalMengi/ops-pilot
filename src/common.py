from pathlib import Path
import time, threading
from collections import defaultdict, deque
from fastapi import FastAPI, Request
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.trustedhost import TrustedHostMiddleware
import os

ROOT = Path(__file__).resolve().parents[1]
def create_app(title):
    app=FastAPI(title=title, version="0.3.0")
    # Per-process, bounded demo rate limiter; not a substitute for reverse proxy quotas.
    started=defaultdict(deque)
    lock=threading.Lock()
    @app.middleware("http")
    async def limits(request: Request, call_next):
        if request.method=="POST":
            try:
                length=int(request.headers.get("content-length", "0"))
            except ValueError:
                return JSONResponse({"detail":"Invalid request size"},status_code=400)
            if length>3_000_000:
                return JSONResponse({"detail":"Request too large (3 MB maximum)"},status_code=413)
            if request.headers.get("transfer-encoding"):
                return JSONResponse({"detail":"Use a bounded request with Content-Length"},status_code=411)
            host=request.client.host if request.client else "unknown"
            now=time.monotonic()
            with lock:
                # A global cap protects the demo even when callers have different IPs.
                for k,lim in [("__global__",60),(host,20)]:
                    q=started[k]
                    while q and now-q[0]>60: q.popleft()
                    if len(q)>=lim:
                        return JSONResponse({"detail":"Demo busy; retry in one minute"},status_code=429)
                if len(started)>2048:
                    for k in list(started):
                        if k!="__global__" and (not started[k] or now-started[k][-1]>60): del started[k]
                    if len(started)>2048:
                        return JSONResponse({"detail":"Demo busy"},status_code=429)
                started["__global__"].append(now); started[host].append(now)
        response=await call_next(request)
        response.headers["X-Content-Type-Options"]="nosniff"
        response.headers["X-Frame-Options"]="DENY"
        return response
    @app.get("/", include_in_schema=False)
    def home(): return FileResponse(ROOT/"web"/"index.html",headers={"Cache-Control":"no-cache"})
    app.mount("/static",StaticFiles(directory=ROOT/"web"),name="static")
    @app.get("/health")
    def health(): return {"status":"ok","version":"0.3.0","app":title}
    return app
