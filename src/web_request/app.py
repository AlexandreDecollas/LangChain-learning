from fastapi import FastAPI, HTTPException

from src.web_request.controller import router as web_router
app = FastAPI(
    title="Chat API – Assistant distant + Agent SQL + PubMed",
    description="API avec chat + agent LangGraph pour SQL et PubMed",
    version="1.2"
)

app.include_router(web_router)

if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="0.0.0.0", port=8000)
