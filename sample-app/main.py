import time

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse, Response
from prometheus_client import CONTENT_TYPE_LATEST, Counter, Histogram, generate_latest

app = FastAPI(title="selfheal sample app")

state = {"broken": False}
REQUESTS = Counter(
    "http_requests_total",
    "Total HTTP requests",
    ["method", "path", "status"],
)
DURATION = Histogram(
    "http_request_duration_seconds",
    "HTTP request duration in seconds",
    ["method", "path"],
)


@app.middleware("http")
async def metrics_middleware(request: Request, call_next):
    if request.url.path == "/metrics":
        return await call_next(request)
    start = time.perf_counter()
    response = await call_next(request)
    elapsed = time.perf_counter() - start
    route = request.scope.get("route")
    path = route.path if route else "unmatched"
    REQUESTS.labels(
        method=request.method, path=path, status=str(response.status_code)
    ).inc()
    DURATION.labels(method=request.method, path=path).observe(elapsed)
    return response


@app.get("/health")
def health():
    if state["broken"]:
        return JSONResponse(
            status_code=503,
            content={"status": "broken", "service": "sample-app"},
        )
    return {"status": "ok", "service": "sample-app"}


@app.get("/work")
def work():
    if state["broken"]:
        return JSONResponse(status_code=500, content={"error": "app is broken"})
    total = sum(range(1000))
    return {"result": total, "service": "sample-app"}


@app.post("/break")
def break_app():
    state["broken"] = True
    return {"broken": True}


@app.post("/reset")
def reset():
    state["broken"] = False
    return {"broken": False}


@app.get("/metrics", include_in_schema=False)
def metrics():
    return Response(generate_latest(), media_type=CONTENT_TYPE_LATEST)
