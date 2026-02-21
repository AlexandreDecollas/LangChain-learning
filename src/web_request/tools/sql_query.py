from langchain_core.tools import tool


@tool
def execute_sql_query(sql: str) -> str:
    """Exécute une requête SQL (simulation pour l'instant). En prod : connecte-toi à la vraie DB."""
    # Simulation
    if "patients" in sql and "65" in sql:
        return "[SIMULATION] 142 patients de plus de 65 ans trouvés."
    return "[SIMULATION] Résultat de la requête : 42 lignes retournées."
