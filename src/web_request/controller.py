from app import app
from src.web_request.model.chat_request import ChatRequest
from src.web_request.web_request_usecase import WebRequestUseCase
from configuration import app_graph, system_prompt

@app.get("/health")
def health():
    return {"status": "ok"}

@app.post("/chat")
async def chat(request: ChatRequest):
    usecase = WebRequestUseCase(configuration)
    return usecase.chat(request)

