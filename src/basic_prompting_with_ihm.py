import streamlit as st
from langchain_ollama import ChatOllama
from langchain_core.prompts import ChatPromptTemplate
from dotenv import load_dotenv
from langchain_core.messages import HumanMessage, AIMessage
from langchain_core.output_parsers import StrOutputParser

def main():

    load_dotenv()  # optionnel, si tu as besoin d'autres vars

    # Remplace tout ce qui était ChatOpenAI(model="gpt-4o-mini")
    llm = ChatOllama(
        model="llama3.2",  # ou mistral:latest, qwen2.5:14b, gemma3:27b, etc.
        base_url="http://192.168.1.45:11434",
        temperature=0.7,
        # num_gpu=999,             # si tu veux forcer GPU (défaut = auto)
        # num_ctx=8192,            # contexte max (défaut souvent 2048 ou 8192)
        # timeout=120,             # secondes
    )

    # Exemple de chain simple
    prompt = ChatPromptTemplate.from_messages([
        ("system",
         "Tu es un assistant sympa, utile et un peu taquin. Réponds de façon naturelle et détaillée."),
        ("placeholder", "{history}"),  # ← pour l'historique
        ("human", "{question}")
    ])

    chain = prompt | llm | StrOutputParser()

    st.title("Chat avec ton modèle local distant 🐙")
    st.caption("Connecté à Ollama sur 192.168.1.45")

    # Initialisation de l'historique dans la session
    if "messages" not in st.session_state:
        st.session_state.messages = []

    # Affichage de l'historique
    for message in st.session_state.messages:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])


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


if __name__ == "__main__":
    main()
