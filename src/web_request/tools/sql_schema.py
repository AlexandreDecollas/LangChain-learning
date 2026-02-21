import requests
from langchain_core.tools import tool


@tool
def get_sql_schema() -> str:
    """Retourne le schéma des tables disponibles pour aider à écrire du SQL."""
    return """
Tables disponibles :
- patients: id (int), age (int), sexe (varchar), date_naissance (date)
- consultations: id (int), patient_id (int), date (date), motif (text)
- diagnostics: id (int), consultation_id (int), code_diag (varchar), date_diag (date)
"""
