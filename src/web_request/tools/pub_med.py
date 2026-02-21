import requests
from langchain_core.tools import tool


@tool
def search_pubmed(query: str, max_results: int = 3) -> str:
    """Recherche des articles scientifiques sur PubMed via API NCBI. Retourne un résumé en max 5 lignes des abstracts pertinents."""
    print(query)
    base_url = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esearch.fcgi"
    params = {
        "db": "pubmed",
        "term": query,
        "retmax": max_results,
        "retmode": "json"
    }
    try:
        # Étape 1: Recherche IDs
        response = requests.get(base_url, params=params)
        response.raise_for_status()
        ids = response.json()["esearchresult"]["idlist"]
        print(ids)

        if not ids:
            return "Aucun résultat trouvé sur PubMed pour cette requête."

        # Étape 2: Fetch abstracts
        fetch_url = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi"
        fetch_params = {
            "db": "pubmed",
            "id": ",".join(ids),
            "retmode": "xml",
            "rettype": "abstract"
        }
        fetch_response = requests.get(fetch_url, params=fetch_params)
        fetch_response.raise_for_status()

        # Parsing simple (on extrait abstracts – en prod, utilise xml.etree ou beautifulsoup)
        from xml.etree import ElementTree as ET
        root = ET.fromstring(fetch_response.text)
        print(fetch_response.text)
        print(root)
        abstracts = []
        for article in root.findall(".//PubmedArticle"):
            # Titre (plus safe)
            title_elem = article.find(".//ArticleTitle")
            title = title_elem.text.strip() if title_elem is not None and title_elem.text else "Sans titre"

            # Abstracts : boucle sur TOUS les AbstractText + gère labels et textes vides
            abstract_texts = []
            for abs_text in article.findall(".//AbstractText"):
                label = abs_text.get("Label", "").strip()
                text = abs_text.text.strip() if abs_text.text else ""
                if label and text:
                    abstract_texts.append(f"{label}: {text}")
                elif text:
                    abstract_texts.append(text)

            abstract = "\n".join(
                abstract_texts) if abstract_texts else "Pas d'abstract disponible"

            # Option : récupère PMID pour contexte
            pmid_elem = article.find(".//PMID")
            pmid = pmid_elem.text if pmid_elem else "Inconnu"

            abstracts.append(f"PMID: {pmid}\nTitre: {title}\nRésumé: {abstract}")

        # Limite à max_results (ex. 5) et formate le summary
        if not abstracts:
            return "Aucun abstract récupéré (erreur format XML ou pas de résultats)."

        summary = "\n\n".join(abstracts[:max_results])
        return f"Résumé PubMed (top {len(abstracts)} résultats):\n{summary}"

    except Exception as e:
        return f"Erreur lors de la recherche PubMed: {str(e)}"
