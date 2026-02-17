# api.py
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import List
from fastapi.responses import StreamingResponse
import asyncio

from langchain_ollama import ChatOllama
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser
from langchain_core.messages import HumanMessage, AIMessage
from dotenv import load_dotenv

load_dotenv()

# ────────────────────────────────────────────────
# Configuration du modèle distant
# ────────────────────────────────────────────────
llm = ChatOllama(
    model="llama3.2",               # ← mets le tag exact que tu utilises
    base_url="http://192.168.1.45:11434",
    temperature=0.7,
)

prompt = ChatPromptTemplate.from_messages([
    ("system", "Tu es un assistant sympa, utile et un peu taquin. Réponds de façon naturelle et détaillée."),
    ("placeholder", "{history}"),
    ("human", "{question}")
])

chain = prompt | llm | StrOutputParser()

# ────────────────────────────────────────────────
# FastAPI
# ────────────────────────────────────────────────
app = FastAPI(
    title="Chat API – Assistant distant",
    description="API simple pour discuter avec un modèle Ollama via LangChain",
    version="1.0"
)

class ChatMessage(BaseModel):
    role: str
    content: str

class ChatRequest(BaseModel):
    messages: List[ChatMessage]
    stream: bool = False


@app.post("/chat")
async def chat(request: ChatRequest):
    """
    Endpoint principal pour discuter.
    Accepte une liste de messages (historique + dernière question).
    Supporte le mode stream (true/false).
    """
    if not request.messages:
        raise HTTPException(status_code=400, detail="Aucun message fourni")

    # Extraire la dernière question (doit être un message "user")
    last_user_msg = next((m for m in reversed(request.messages) if m.role == "user"), None)
    if not last_user_msg:
        raise HTTPException(status_code=400, detail="Aucun message utilisateur trouvé")

    question = last_user_msg.content

    # Construire l'historique au format LangChain
    history = []
    for msg in request.messages[:-1]:  # on exclut le dernier (celui qu'on envoie)
        if msg.role == "user":
            history.append(HumanMessage(content=msg.content))
        elif msg.role == "assistant":
            history.append(AIMessage(content=msg.content))

    if request.stream:
        # ─── Streaming ────────────────────────────────────────
        async def stream_generator():
            try:
                full = ""
                async for chunk in chain.astream({"question": question, "history": history}):
                    full += chunk
                    yield f"data: {chunk}\n\n"
                yield "data: [DONE]\n\n"
            except Exception as e:
                yield f"data: [ERROR] {str(e)}\n\n"
                yield "data: [DONE]\n\n"

        return StreamingResponse(
            stream_generator(),
            media_type="text/event-stream",
            headers={"Cache-Control": "no-cache"}
        )

    else:
        # ─── Réponse complète ─────────────────────────────────
        try:
            if "[REQ]" in question:
                print("Generate SQL Request")
                response = await chain.ainvoke({"question": f"""
            Tu es un analyste SQL expert. Écris une requête SQL PostgreSQL pour : "{question }"
            Tables disponibles : patients, consultations, diagnostics.
            Retourne UNIQUEMENT la requête SQL.
            """, "history": history})
                return {"response": response}
            if "[EXEC REQ]" == question:
                print("Execute SQL Request")
                exec_result = "XXXXXXXXX RESULT OF THE SQL QUERY XXXXXXXX"
                return {"response": exec_result}
            response = await chain.ainvoke({"question": {question }, "history": history})
            return {"response": response}
        except Exception as e:
            raise HTTPException(status_code=500, detail=str(e))

@app.get("/health")
def health():
    return {"status": "ok"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)