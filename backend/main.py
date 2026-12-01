from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from backend.routers import voice, patients, appointments, analytics, chat

app = FastAPI(title="HealthAgent API", version="1.0.0")


@app.middleware("http")
async def catch_unhandled_exceptions(request: Request, call_next):
    # A bare `Exception` handler registered via @app.exception_handler runs in
    # Starlette's ServerErrorMiddleware, which sits OUTSIDE CORSMiddleware —
    # its response never gets CORS headers, so the browser reports a
    # misleading CORS error instead of the real 500. FastAPI's add_middleware
    # inserts each new middleware at the front of the stack, so this must be
    # registered BEFORE CORSMiddleware to end up INSIDE it (closer to the
    # router) — that way CORSMiddleware still sees the response we return.
    try:
        return await call_next(request)
    except Exception as exc:
        return JSONResponse(status_code=500, content={"detail": str(exc)})


app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


app.include_router(voice.router)
app.include_router(patients.router)
app.include_router(appointments.router)
app.include_router(analytics.router)
app.include_router(chat.router)


@app.get("/health")
def health():
    return {"status": "ok", "version": "1.0.0"}
