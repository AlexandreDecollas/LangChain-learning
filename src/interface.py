import streamlit as st
from langchain_ollama import ChatOllama
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser
from langchain_core.messages import HumanMessage, AIMessage
from dotenv import load_dotenv

load_dotenv()  # Si tu as d'autres vars dans .env

# ────────────────────────────────────────────────
# Configuration du modèle distant
# ────────────────────────────────────────────────
llm = ChatOllama(
    model="llama3.2",
    # ← change si tu utilises un autre tag (ex: llama3.2:3b-instruct)
    base_url="http://192.168.1.45:11434",
    temperature=0.7,
    # num_ctx=8192,                    # décommente si besoin de plus de contexte
)

# Prompt système + historique
prompt = ChatPromptTemplate.from_messages([
    ("system",
     "Tu es un assistant sympa, utile et un peu taquin. Réponds de façon naturelle et détaillée."),
    ("placeholder", "{history}"),  # ← pour l'historique
    ("human", "{question}")
])

# Chain complète
chain = prompt | llm | StrOutputParser()

# ────────────────────────────────────────────────
# Interface Streamlit
# ────────────────────────────────────────────────
st.title("Chat avec ton modèle local distant 🐙")
st.caption("Connecté à Ollama sur 192.168.1.45")

# Initialisation de l'historique dans la session
if "messages" not in st.session_state:
    st.session_state.messages = []

# Affichage de l'historique
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

# Zone de saisie
if prompt_input := st.chat_input("Pose-moi ta question..."):
    # Ajoute le message utilisateur à l'historique
    st.session_state.messages.append({"role": "user", "content": prompt_input})

    # Affiche le message utilisateur
    with st.chat_message("user"):
        st.markdown(prompt_input)

    # Prépare l'historique pour le prompt (format messages)
    history = []
    for msg in st.session_state.messages[:-1]:  # sans le dernier (celui qu'on envoie)
        if msg["role"] == "user":
            history.append(HumanMessage(content=msg["content"]))
        else:
            history.append(AIMessage(content=msg["content"]))

    # Appel au modèle avec streaming
    with st.chat_message("assistant"):
        message_placeholder = st.empty()
        full_response = ""

        # Streaming de la réponse
        for chunk in chain.stream({
            "question": prompt_input,
            "history": history
        }):
            full_response += chunk
            message_placeholder.markdown(full_response + "▌")

        message_placeholder.markdown(full_response)

    # Ajoute la réponse à l'historique
    st.session_state.messages.append({"role": "assistant", "content": full_response})

# Bouton pour effacer l'historique
if st.button("Effacer la conversation"):
    st.session_state.messages = []
    st.rerun()