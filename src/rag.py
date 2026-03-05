import os

import streamlit as st
from pathlib import Path

import torch
from langchain_classic.chains.combine_documents import create_stuff_documents_chain
from langchain_classic.chains.retrieval import create_retrieval_chain
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_core.prompts import ChatPromptTemplate
from langchain_community.document_loaders import UnstructuredPDFLoader
from langchain_ollama import ChatOllama
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_community.vectorstores import FAISS

# ===================== CONFIG LLM & EMBEDDINGS =====================
llm = ChatOllama(
    model="qwen3-coder-next",
    base_url=os.getenv("MODEL_URL", "http://192.168.1.45:11434"),
    temperature=0.0,
    # num_ctx=16384,               # augmente si le contexte est trop court
    # timeout=180,
)

embeddings = HuggingFaceEmbeddings(
    model_name="intfloat/multilingual-e5-large-instruct",
    model_kwargs={"device": "cuda" if torch.cuda.is_available() else "cpu"},
    # encode_kwargs={"normalize_embeddings": True}  # souvent utile pour cosine
)

# ===================== STREAMLIT APP =====================
st.title("🧪 Test RAG PDF Patients – Local Ollama")
st.caption("Ollama + embeddings HF multilingual-e5-large • 100% local • Conforme HDS")

pdf_path = st.text_input("Chemin complet du PDF",
                         value=str("/path/to/my.pdf"))

if st.button("📥 Parser + Indexer le PDF") and pdf_path:
    if not Path(pdf_path).is_file():
        st.error("Le fichier n'existe pas. Vérifie le chemin.")
    else:
        with st.spinner("Parsing + embedding en cours..."):
            try:
                loader = UnstructuredPDFLoader(
                    pdf_path,
                    mode="elements",
                    strategy="hi_res",
                    infer_table_structure=True
                )
                docs = loader.load()

                splitter = RecursiveCharacterTextSplitter(
                    chunk_size=1400,
                    chunk_overlap=350,
                    separators=["\n\n", "\n", ". ", " ", ""]
                )
                chunks = splitter.split_documents(docs)

                vectorstore = FAISS.from_documents(chunks, embeddings)
                vectorstore.save_local("faiss_index_test")

                st.success(f"Index créé : {len(chunks)} chunks")
            except Exception as e:
                st.error(f"Erreur lors du traitement : {str(e)}")

# ===================== CHAT RAG =====================
if Path("faiss_index_test").exists():
    vectorstore = FAISS.load_local(
        "faiss_index_test",
        embeddings,
        allow_dangerous_deserialization=True
        # uniquement pour PoC ; en prod → signer ou autre mécanisme
    )
    retriever = vectorstore.as_retriever(search_kwargs={"k": 6})

    prompt_template = ChatPromptTemplate.from_messages([
        ("system", """Tu es un assistant médical expert. Réponds **uniquement** avec les informations présentes dans les extraits fournis.
Utilise un langage clair, professionnel et factuel. Cite la section ou la page quand c'est pertinent.
Ne fais aucune supposition, n'ajoute aucune information extérieure au document."""),
        ("human", "Question : {input}\n\nContexte : {context}"),
    ])

    question_answer_chain = create_stuff_documents_chain(llm, prompt_template)
    rag_chain = create_retrieval_chain(retriever, question_answer_chain)

    # Chat UI
    if "messages" not in st.session_state:
        st.session_state.messages = []

    for msg in st.session_state.messages:
        with st.chat_message(msg["role"]):
            st.markdown(msg["content"])

    if question := st.chat_input("Pose ta question sur le contenu du PDF"):
        st.session_state.messages.append({"role": "user", "content": question})
        with st.chat_message("user"):
            st.markdown(question)

        with st.chat_message("assistant"):
            with st.spinner("Recherche + génération..."):
                try:
                    response = rag_chain.invoke({"input": question})
                    answer = response["answer"]
                    st.markdown(answer)
                    st.session_state.messages.append(
                        {"role": "assistant", "content": answer})
                except Exception as e:
                    st.error(f"Erreur lors de la génération : {str(e)}")
else:
    st.info("Indexe d'abord un PDF pour activer le chat RAG.")

st.caption("🔒 Tout local • Pas d'appel cloud • Données patients jamais exfiltrées")
