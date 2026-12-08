from fastapi import FastAPI

app = FastAPI(title="DevDocs AI")


@app.get("/")
async def root():
    return {"message": "DevDocs AI API is running"}


@app.get("/health")
async def health():
    return {"status": "healthy"}
