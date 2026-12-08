from fastapi import FastAPI

app = FastAPI(title="Frame API", version="0.1.0")

@app.get("/api/v1/health", tags=["system"])
async def health() -> dict[str, str]:
    return {"status": "ok", "version": "0.1.0"}
