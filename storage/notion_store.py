import os
from typing import List, Optional
import requests
from models import Candidate


class NotionStore:
    """
    Almacenamiento en Notion.
    Requiere: NOTION_TOKEN y NOTION_DATABASE_ID
    """
    def __init__(self):
        self.token = os.getenv("NOTION_TOKEN")
        self.database_id = os.getenv("NOTION_DATABASE_ID")
        
        if not self.token or not self.database_id:
            raise ValueError("Faltan variables de entorno: NOTION_TOKEN y/o NOTION_DATABASE_ID")
        
        self.headers = {
            "Authorization": f"Bearer {self.token}",
            "Content-Type": "application/json",
            "Notion-Version": "2022-06-28"
        }
        self.base_url = "https://api.notion.com/v1"
    
    def _candidate_to_properties(self, c: Candidate) -> dict:
        """Convierte un Candidate a propiedades de Notion"""
        properties = {
            "ID": {"rich_text": [{"text": {"content": c.id}}]},
            "Nombre": {"title": [{"text": {"content": c.nombre or "Sin nombre"}}]},
        }
        
        if c.apellidos:
            properties["Apellidos"] = {"rich_text": [{"text": {"content": c.apellidos}}]}
        if c.email:
            properties["Email"] = {"email": c.email}
        if c.telefono:
            properties["Teléfono"] = {"phone_number": c.telefono}
        if c.ubicacion:
            properties["Ubicación"] = {"rich_text": [{"text": {"content": c.ubicacion}}]}
        if c.rol_objetivo:
            properties["Rol objetivo"] = {"rich_text": [{"text": {"content": c.rol_objetivo}}]}
        if c.seniority:
            properties["Seniority"] = {"select": {"name": c.seniority}}
        
        if c.tecnologias:
            properties["Tecnologías"] = {
                "multi_select": [{"name": tech} for tech in c.tecnologias[:100]]  # Límite de Notion
            }
        
        if c.idiomas:
            properties["Idiomas"] = {"rich_text": [{"text": {"content": ", ".join(c.idiomas)}}]}
        
        if c.años_experiencia is not None:
            properties["Años experiencia"] = {"number": c.años_experiencia}
        
        if c.disponibilidad:
            properties["Disponibilidad"] = {"rich_text": [{"text": {"content": c.disponibilidad}}]}
        
        if c.tipo_disponibilidad:
            properties["Tipo disponibilidad"] = {"select": {"name": c.tipo_disponibilidad}}
        
        if c.salario_deseado:
            properties["Salario deseado"] = {"rich_text": [{"text": {"content": c.salario_deseado}}]}
        
        return properties
    
    def _properties_to_candidate(self, page: dict) -> Candidate:
        """Convierte propiedades de Notion a Candidate"""
        props = page.get("properties", {})
        
        def get_text(prop_name: str, default: str = "") -> Optional[str]:
            prop = props.get(prop_name, {})
            if prop.get("type") == "title":
                texts = prop.get("title", [])
            elif prop.get("type") == "rich_text":
                texts = prop.get("rich_text", [])
            else:
                return default or None
            
            if texts:
                return texts[0].get("text", {}).get("content", default) or None
            return default or None
        
        def get_select(prop_name: str) -> Optional[str]:
            prop = props.get(prop_name, {})
            select = prop.get("select")
            return select.get("name") if select else None
        
        def get_multi_select(prop_name: str) -> List[str]:
            prop = props.get(prop_name, {})
            items = prop.get("multi_select", [])
            return [item.get("name") for item in items if item.get("name")]
        
        def get_number(prop_name: str) -> Optional[float]:
            prop = props.get(prop_name, {})
            return prop.get("number")
        
        def get_email(prop_name: str) -> Optional[str]:
            prop = props.get(prop_name, {})
            return prop.get("email")
        
        def get_phone(prop_name: str) -> Optional[str]:
            prop = props.get(prop_name, {})
            return prop.get("phone_number")
        
        # Extraer idiomas del campo de texto
        idiomas_text = get_text("Idiomas", "")
        idiomas = [i.strip() for i in idiomas_text.split(",") if i.strip()] if idiomas_text else []
        
        return Candidate(
            id=get_text("ID") or page["id"],
            nombre=get_text("Nombre"),
            apellidos=get_text("Apellidos"),
            email=get_email("Email"),
            telefono=get_phone("Teléfono"),
            ubicacion=get_text("Ubicación"),
            rol_objetivo=get_text("Rol objetivo"),
            seniority=get_select("Seniority"),
            tecnologias=get_multi_select("Tecnologías"),
            idiomas=idiomas,
            años_experiencia=get_number("Años experiencia"),
            disponibilidad=get_text("Disponibilidad"),
            tipo_disponibilidad=get_select("Tipo disponibilidad"),
            salario_deseado=get_text("Salario deseado"),
            fuente_cv=None,
            fuente_rol=None,
            raw_json={}
        )
    
    def save_candidate(self, c: Candidate) -> str:
        """Guarda un candidato en Notion"""
        url = f"{self.base_url}/pages"
        
        payload = {
            "parent": {"database_id": self.database_id},
            "properties": self._candidate_to_properties(c)
        }
        
        resp = requests.post(url, headers=self.headers, json=payload)
        resp.raise_for_status()
        
        return resp.json()["id"]
    
    def list_candidates(self) -> List[Candidate]:
        """Lee todos los candidatos de Notion"""
        url = f"{self.base_url}/databases/{self.database_id}/query"
        
        all_results = []
        has_more = True
        start_cursor = None
        
        while has_more:
            payload = {}
            if start_cursor:
                payload["start_cursor"] = start_cursor
            
            resp = requests.post(url, headers=self.headers, json=payload)
            resp.raise_for_status()
            data = resp.json()
            
            all_results.extend(data.get("results", []))
            has_more = data.get("has_more", False)
            start_cursor = data.get("next_cursor")
        
        candidates = [self._properties_to_candidate(page) for page in all_results]
        return candidates
    
    def get_candidate(self, candidate_id: str) -> Optional[Candidate]:
        """Busca un candidato por ID"""
        candidates = self.list_candidates()
        return next((c for c in candidates if c.id == candidate_id), None)
    
    def update_candidate(self, page_id: str, updates: dict) -> bool:
        """Actualiza un candidato en Notion"""
        url = f"{self.base_url}/pages/{page_id}"
        
        # Convertir updates a propiedades de Notion
        properties = {}
        
        if "nombre" in updates and updates["nombre"]:
            properties["Nombre"] = {"title": [{"text": {"content": updates["nombre"]}}]}
        if "seniority" in updates and updates["seniority"]:
            properties["Seniority"] = {"select": {"name": updates["seniority"]}}
        # ... agregar más campos según necesites
        
        payload = {"properties": properties}
        
        resp = requests.patch(url, headers=self.headers, json=payload)
        resp.raise_for_status()
        
        return True
