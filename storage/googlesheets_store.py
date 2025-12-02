import os
from typing import List, Optional
from google.oauth2 import service_account
from googleapiclient.discovery import build
from models import Candidate


class GoogleSheetsStore:
    """
    Almacenamiento en Google Sheets.
    Requiere: GOOGLE_SHEETS_CREDENTIALS_PATH y GOOGLE_SHEETS_SPREADSHEET_ID
    """
    def __init__(self):
        creds_path = os.getenv("GOOGLE_SHEETS_CREDENTIALS_PATH")
        self.spreadsheet_id = os.getenv("GOOGLE_SHEETS_SPREADSHEET_ID")
        self.sheet_name = os.getenv("GOOGLE_SHEETS_SHEET_NAME", "Candidatos")
        
        if not creds_path or not self.spreadsheet_id:
            raise ValueError(
                "Faltan variables de entorno: GOOGLE_SHEETS_CREDENTIALS_PATH y/o GOOGLE_SHEETS_SPREADSHEET_ID"
            )
        
        credentials = service_account.Credentials.from_service_account_file(
            creds_path,
            scopes=["https://www.googleapis.com/auth/spreadsheets"]
        )
        self.service = build("sheets", "v4", credentials=credentials)
        self.sheet = self.service.spreadsheets()
        
        # Asegurar que existe la hoja con headers
        self._ensure_sheet_headers()
    
    def _ensure_sheet_headers(self):
        """Crea headers en la primera fila si no existen"""
        headers = [
            "ID", "Nombre", "Apellidos", "Email", "Teléfono", "Ubicación",
            "Rol objetivo", "Seniority", "Tecnologías", "Idiomas",
            "Años experiencia", "Disponibilidad", "Tipo disponibilidad",
            "Salario deseado", "CV origen", "Rol origen", "Fecha registro"
        ]
        
        # Leer primera fila
        result = self.sheet.values().get(
            spreadsheetId=self.spreadsheet_id,
            range=f"{self.sheet_name}!A1:Q1"
        ).execute()
        
        values = result.get("values", [])
        
        # Si está vacía, escribir headers
        if not values:
            self.sheet.values().update(
                spreadsheetId=self.spreadsheet_id,
                range=f"{self.sheet_name}!A1:Q1",
                valueInputOption="RAW",
                body={"values": [headers]}
            ).execute()
    
    def save_candidate(self, c: Candidate) -> str:
        """Guarda un candidato al final de la hoja"""
        from datetime import datetime
        
        row = [
            c.id,
            c.nombre or "",
            c.apellidos or "",
            c.email or "",
            c.telefono or "",
            c.ubicacion or "",
            c.rol_objetivo or "",
            c.seniority or "",
            ", ".join(c.tecnologias or []),
            ", ".join(c.idiomas or []),
            c.años_experiencia or "",
            c.disponibilidad or "",
            c.tipo_disponibilidad or "",
            c.salario_deseado or "",
            c.fuente_cv or "",
            c.fuente_rol or "",
            datetime.now().isoformat()
        ]
        
        self.sheet.values().append(
            spreadsheetId=self.spreadsheet_id,
            range=f"{self.sheet_name}!A:Q",
            valueInputOption="USER_ENTERED",
            insertDataOption="INSERT_ROWS",
            body={"values": [row]}
        ).execute()
        
        return c.id
    
    def list_candidates(self) -> List[Candidate]:
        """Lee todos los candidatos de la hoja"""
        result = self.sheet.values().get(
            spreadsheetId=self.spreadsheet_id,
            range=f"{self.sheet_name}!A2:Q"  # Desde fila 2 (sin headers)
        ).execute()
        
        rows = result.get("values", [])
        candidates: List[Candidate] = []
        
        for row in rows:
            # Asegurar que tenemos todos los campos
            while len(row) < 17:
                row.append("")
            
            tecnologias = [t.strip() for t in row[8].split(",") if t.strip()]
            idiomas = [i.strip() for i in row[9].split(",") if i.strip()]
            
            candidates.append(
                Candidate(
                    id=row[0],
                    nombre=row[1] or None,
                    apellidos=row[2] or None,
                    email=row[3] or None,
                    telefono=row[4] or None,
                    ubicacion=row[5] or None,
                    rol_objetivo=row[6] or None,
                    seniority=row[7] or None,
                    tecnologias=tecnologias,
                    idiomas=idiomas,
                    años_experiencia=float(row[10]) if row[10] else None,
                    disponibilidad=row[11] or None,
                    tipo_disponibilidad=row[12] or None,
                    salario_deseado=row[13] or None,
                    fuente_cv=row[14] or None,
                    fuente_rol=row[15] or None,
                    raw_json={}
                )
            )
        
        return candidates
    
    def get_candidate(self, candidate_id: str) -> Optional[Candidate]:
        """Busca un candidato por ID"""
        candidates = self.list_candidates()
        return next((c for c in candidates if c.id == candidate_id), None)
    
    def update_candidate(self, candidate_id: str, updates: dict) -> bool:
        """Actualiza un candidato existente"""
        # Buscar la fila del candidato
        result = self.sheet.values().get(
            spreadsheetId=self.spreadsheet_id,
            range=f"{self.sheet_name}!A:A"
        ).execute()
        
        ids = result.get("values", [])
        row_index = None
        
        for idx, id_row in enumerate(ids[1:], start=2):  # Empezar desde fila 2
            if id_row and id_row[0] == candidate_id:
                row_index = idx
                break
        
        if not row_index:
            return False
        
        # Obtener candidato actual
        candidate = self.get_candidate(candidate_id)
        if not candidate:
            return False
        
        # Aplicar actualizaciones
        for key, value in updates.items():
            if hasattr(candidate, key):
                setattr(candidate, key, value)
        
        # Actualizar fila
        row = [
            candidate.id,
            candidate.nombre or "",
            candidate.apellidos or "",
            candidate.email or "",
            candidate.telefono or "",
            candidate.ubicacion or "",
            candidate.rol_objetivo or "",
            candidate.seniority or "",
            ", ".join(candidate.tecnologias or []),
            ", ".join(candidate.idiomas or []),
            candidate.años_experiencia or "",
            candidate.disponibilidad or "",
            candidate.tipo_disponibilidad or "",
            candidate.salario_deseado or "",
            candidate.fuente_cv or "",
            candidate.fuente_rol or "",
        ]
        
        self.sheet.values().update(
            spreadsheetId=self.spreadsheet_id,
            range=f"{self.sheet_name}!A{row_index}:P{row_index}",
            valueInputOption="USER_ENTERED",
            body={"values": [row]}
        ).execute()
        
        return True
