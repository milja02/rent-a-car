from fastapi import FastAPI

app = FastAPI(title="Maintenance API", version="1.0.0")


@app.get("/health", include_in_schema=False)
def health():
    return {"status": "ok"}
