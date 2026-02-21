from typing import List

from pydantic import BaseModel

from src.web_request.model.chat_message import ChatMessage


class ChatRequest(BaseModel):
    messages: List[ChatMessage]
    stream: bool = False
