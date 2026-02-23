from fastapi import APIRouter, Depends

from src.web_request import configuration
from src.web_request.model.chat_request import ChatRequest
from src.web_request.web_request_usecase import WebRequestUseCase

from functools import lru_cache
router = APIRouter(prefix="", tags=["main"])

@lru_cache()
def get_usecase():
    return WebRequestUseCase(configuration)

@router.post("/chat")
async def chat(request: ChatRequest, usecase: WebRequestUseCase = Depends(get_usecase)):
    return await usecase.chat(request)

