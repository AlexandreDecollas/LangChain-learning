# serve.py
from fastapi import FastAPI
from langchain_ollama import ChatOllama
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser
from langchain_core.messages import HumanMessage, AIMessage
from langserve import add_routes
from dotenv import load_dotenv

load_dotenv()  # si tu as besoin

# Le LLM distant
llm = ChatOllama(
    model="llama3.2:3b",               # ← ton tag réel
    base_url="http://192.168.1.45:11434",
    temperature=0.7,
    # num_ctx=8192,                    # si tu veux plus de contexte
)

# Le prompt avec placeholder pour l'historique
prompt = ChatPromptTemplate.from_messages([
    ("system", "Tu es un assistant sympa, utile et un peu taquin. Réponds de façon naturelle et détaillée."),
    ("placeholder", "{history}"),      # ← ici l'historique arrive
    ("human", "{input}"),              # le dernier message user
])

# La chain (prompt → LLM → str)
chain = prompt | llm | StrOutputParser()

# App FastAPI
app = FastAPI(
    title="Mon Assistant Perso via LangChain",
    version="0.1",
    description="API compatible OpenAI pour mon chain custom"
)

# Expose la chain sous le chemin /assistant
# → endpoints : /assistant/invoke, /assistant/stream, /assistant/batch, /assistant/playground
# Et surtout /v1/chat/completions (OpenAI compatible)
add_routes(
    app,
    chain,
    path="/assistant",                     # nom du chemin (tu peux mettre "/v1" si tu veux écraser)
    config_keys=["configurable"],          # optionnel, pour mémoire configurable plus tard
)

# Optionnel : un endpoint racine pour tester
@app.get("/")
def read_root():
    return {"message": "LangServe API prête – essaie /assistant/playground pour tester en UI"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8001, reload=True)  # port 8001 pour ne pas toucher 11434