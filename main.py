from fastapi import FastAPI
from fastapi.responses import JSONResponse
import uvicorn

app = FastAPI(title="PC Controller API", version="0.1.0")


@app.get("/")
def read_root():
    return {"message": "PC Controller API is up"}


@app.get("/health")
def health_check():
    return {"status": "ok"}


if __name__ == "__main__":
    # For local development. In production, use: uvicorn main:app --host 0.0.0.0 --port 8000
    uvicorn.run("main:app", host="127.0.0.1", port=8000, reload=True)
