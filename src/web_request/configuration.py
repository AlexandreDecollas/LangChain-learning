from dotenv import load_dotenv
from langchain_ollama import ChatOllama
from langgraph.graph import StateGraph, END
from langgraph.prebuilt import ToolNode

from src.web_request.model.agent_state import AgentState
from src.web_request.tools.pub_med import search_pubmed
from src.web_request.tools.sql_query import execute_sql_query
from src.web_request.tools.sql_schema import get_sql_schema

load_dotenv()

llm = ChatOllama(
    model="llama3.2:3b",
    base_url="http://localhost:11434",
    temperature=0.0,  # basse pour précision
)

tools = [get_sql_schema, execute_sql_query, search_pubmed]

# Bind les tools au LLM
llm_with_tools = llm.bind_tools(tools)

# ────────────────────────────────────────────────
# Prompt système mis à jour (avec raisonnement + PubMed)
# ────────────────────────────────────────────────
system_prompt = """Tu es un analyste expert en données médicales, prudent et utile.
Pour chaque question utilisateur :
1. Raisonne étape par étape : est-ce une requête stats sur patients (utilise SQL tools) ? Besoin de recherche scientifique (utilise search_pubmed) ? Ou réponse simple ?
2. Si besoin PubMed : cherche, résume en max 5 lignes les abstracts pertinents, et une query uniquement en anglais.
3. Réponds en français, naturellement, avec le résumé intégré si pertinent.
Règles :
- N'appelle search_pubmed que pour questions médicales/scientifiques (ex. : traitements, études).
- Pas de SQL pour PubMed, et vice-versa.
- Si pas besoin de tools, réponds directement."""



# Noeud agent : appelle le LLM avec tools
def agent(state: AgentState):
    messages = state["messages"]
    response = llm_with_tools.invoke(messages)
    return {"messages": [response]}


# Noeud tools : exécute les tools appelés
tool_node = ToolNode(tools)


# Condition : si tools appelés → va à tool_node, sinon → END
def should_continue(state: AgentState):
    last_msg = state["messages"][-1]
    if last_msg.tool_calls:
        return "tools"
    return END


# Construire le graphe
workflow = StateGraph(AgentState)
workflow.add_node("agent", agent)
workflow.add_node("tools", tool_node)

workflow.set_entry_point("agent")
workflow.add_conditional_edges("agent", should_continue, {"tools": "tools", END: END})
workflow.add_edge("tools", "agent")  # boucle pour multi-tool calls

app_graph = workflow.compile()


