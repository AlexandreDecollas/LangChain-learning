from langchain_ollama import ChatOllama
from langchain_core.prompts import ChatPromptTemplate
from dotenv import load_dotenv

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
    prompt = ChatPromptTemplate.from_template(
        "Tu es un assistant pirate. Réponds en mode pirate à : {question}"
    )

    chain = prompt | llm

    print(chain.invoke({"question": "Comment faire un gâteau au chocolat ?"}))

if __name__ == "__main__":
    main()
