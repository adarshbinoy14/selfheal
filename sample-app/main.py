from fastapi import FastAPI
from fastapi.responses import JSONResponse

app = FastAPI(title="selfheal sample app")

state = {"broken": False}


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
