import os
from typing import List
import requests
from models import Candidate


class AirtableStore:
    def __init__(self):
        self.api_key = os.getenv("AIRTABLE_TOKEN")
        self.base_id = os.getenv("AIRTABLE_BASE_ID")
        self.table_name = os.getenv("AIRTABLE_TABLE_NAME", "Candidatos")
        self.base_url = f"https://api.airtable.com/v0/{self.base_id}/{self.table_name}"
        self.headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
        }

    def save_candidate(self, c: Candidate) -> str:
        """
        Guarda un candidato en Airtable.
        Solo usamos los campos que EXISTEN en tu tabla:
        ID, Nombre, Email, Teléfono, Ubicación, Rol objetivo,
        Seniority, Tecnologías, Idiomas, Años experiencia,
        Disponibilidad, Salario deseado.
        """
        fields = {
            "ID": c.id,
            "Nombre": c.nombre,
            "Email": c.email,
            "Teléfono": c.telefono,
            "Ubicación": c.ubicacion,
            "Rol objetivo": c.rol_objetivo,
            "Seniority": c.seniority,
            "Tecnologías": ", ".join(c.tecnologias or []),
            "Idiomas": ", ".join(c.idiomas or []),
            "Años experiencia": c.años_experiencia,
            "Disponibilidad": c.disponibilidad,
            "Salario deseado": c.salario_deseado,
        }

        payload = {
            "fields": {k: v for k, v in fields.items() if v is not None}
        }

        resp = requests.post(self.base_url, headers=self.headers, json=payload)
        resp.raise_for_status()
        return resp.json()["id"]

    def list_candidates(self) -> List[Candidate]:
        """
        Lee todos los candidatos desde Airtable y los mapea a Candidate.
        """
        params = {}
        records = []

        while True:
            resp = requests.get(self.base_url, headers=self.headers, params=params)
            resp.raise_for_status()
            data = resp.json()
            records.extend(data.get("records", []))
            offset = data.get("offset")
            if not offset:
                break
            params["offset"] = offset

        candidates: List[Candidate] = []
        for r in records:
            f = r.get("fields", {})
            tecnologias = [
                t.strip()
                for t in (f.get("Tecnologías", "") or "").split(",")
                if t.strip()
            ]
            idiomas = [
                i.strip()
                for i in (f.get("Idiomas", "") or "").split(",")
                if i.strip()
            ]

            candidates.append(
                Candidate(
                    id=f.get("ID") or r["id"],
                    nombre=f.get("Nombre"),
                    # No hay Apellidos en tu tabla → None
                    apellidos=None,
                    email=f.get("Email"),
                    telefono=f.get("Teléfono"),
                    ubicacion=f.get("Ubicación"),
                    rol_objetivo=f.get("Rol objetivo"),
                    seniority=f.get("Seniority"),
                    tecnologias=tecnologias,
                    idiomas=idiomas,
                    años_experiencia=f.get("Años experiencia"),
                    disponibilidad=f.get("Disponibilidad"),
                    tipo_disponibilidad=None,
                    salario_deseado=f.get("Salario deseado"),
                    fuente_cv=None,
                    fuente_rol=None,
                    raw_json={},
                )
            )
        return candidates
