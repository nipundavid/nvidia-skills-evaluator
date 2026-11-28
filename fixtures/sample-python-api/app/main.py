from fastapi import FastAPI

from app.users import router as users_router

app = FastAPI(
    title="Sample Python API",
    version="0.1.0",
    description="A small API used for documentation-skill evaluation.",
)

app.include_router(users_router)


@app.get("/health", tags=["health"])
def health_check() -> dict[str, str]:
    return {"status": "ok"}
