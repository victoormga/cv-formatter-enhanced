import os

def get_store():
    """
    Retorna el almacenamiento configurado según STORAGE_BACKEND:
    - 'airtable' (default)
    - 'googlesheets'
    - 'notion'
    """
    backend = os.getenv("STORAGE_BACKEND", "airtable").lower()
    
    if backend == "airtable":
        from storage.airtable_store import AirtableStore
        return AirtableStore()
    elif backend == "googlesheets":
        from storage.googlesheets_store import GoogleSheetsStore
        return GoogleSheetsStore()
    elif backend == "notion":
        from storage.notion_store import NotionStore
        return NotionStore()
    else:
        raise ValueError(f"STORAGE_BACKEND no soportado: {backend}")