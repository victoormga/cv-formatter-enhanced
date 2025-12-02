from pydantic import BaseModel
from typing import List, Optional, Dict, Any
from uuid import uuid4
from datetime import datetime


class Candidate(BaseModel):
    id: str
    nombre: Optional[str] = None
    apellidos: Optional[str] = None
    email: Optional[str] = None
    telefono: Optional[str] = None
    ubicacion: Optional[str] = None

    rol_objetivo: Optional[str] = None
    seniority: Optional[str] = None
    tecnologias: List[str] = []
    idiomas: List[str] = []
    años_experiencia: Optional[float] = None
    disponibilidad: Optional[str] = None
    tipo_disponibilidad: Optional[str] = None

    salario_deseado: Optional[str] = None
    fuente_cv: Optional[str] = None
    fuente_rol: Optional[str] = None
    
    # Campos nuevos para seguimiento y categorización
    tags: List[str] = []
    notas: Optional[str] = None
    estado: Optional[str] = None  # "nuevo", "contactado", "entrevista", "descartado", "contratado"
    prioridad: Optional[str] = None  # "alta", "media", "baja"
    fecha_registro: Optional[datetime] = None
    ultima_actualizacion: Optional[datetime] = None

    raw_json: Dict[str, Any] = {}

    @classmethod
    def from_json(cls, datos: Dict[str, Any], cv_filename: str, rol_filename: str) -> "Candidate":
        """
        Mapea el JSON que sale de generador_informe.py al modelo Candidate.
        Está alineado con el schema_hint de generador_informe.py
        """

        # ------------ TECNOLOGÍAS ------------
        # 1) skills directos
        raw_tecnologias = datos.get("skills", []) or []
        # 2) tecnologías dentro de cada experiencia
        for e in datos.get("experiencia", []) or []:
            for t in e.get("tecnologias", []) or []:
                raw_tecnologias.append(t)

        tecnologias: List[str] = []
        for t in raw_tecnologias:
            if isinstance(t, str):
                tecnologias.append(t.strip())
        # dedupe manteniendo orden
        seen = set()
        tecnologias_norm: List[str] = []
        for t in tecnologias:
            tl = t.lower()
            if tl not in seen:
                seen.add(tl)
                tecnologias_norm.append(t)

        # ------------ IDIOMAS ------------
        raw_idiomas = datos.get("idiomas", []) or []
        idiomas: List[str] = []
        for i in raw_idiomas:
            if isinstance(i, str):
                idiomas.append(i)
            elif isinstance(i, dict):
                idioma = (i.get("idioma") or "").strip()
                nivel = (i.get("nivel") or "").strip()
                if idioma and nivel:
                    idiomas.append(f"{idioma} ({nivel})")
                elif idioma:
                    idiomas.append(idioma)
        idiomas = [i for i in idiomas if i]

        # ------------ CAMPOS BÁSICOS ------------
        nombre = datos.get("nombre")
        apellidos = datos.get("apellidos")
        email = datos.get("email")
        telefono = datos.get("telefono")
        ubicacion = datos.get("ubicacion")

        # Rol objetivo
        habilidades = datos.get("habilidades") or {}
        titulo = datos.get("titulo")
        perfil_principal = habilidades.get("perfil_principal")
        rol_objetivo = titulo or perfil_principal

        # Seniority - mejorado con inferencia
        seniority = datos.get("seniority")
        if not seniority:
            seniority = cls._inferir_seniority(datos, tecnologias_norm)

        # Años de experiencia
        años_experiencia = datos.get("anios_experiencia") or datos.get("años_experiencia")
        if not años_experiencia:
            años_experiencia = cls._calcular_años_experiencia(datos)

        # Disponibilidad / salario
        disponibilidad = datos.get("disponibilidad")
        tipo_disponibilidad = datos.get("tipo_disponibilidad")
        salario_deseado = datos.get("salario_deseado")

        return cls(
            id=str(uuid4()),
            nombre=nombre,
            apellidos=apellidos,
            email=email,
            telefono=telefono,
            ubicacion=ubicacion,
            rol_objetivo=rol_objetivo,
            seniority=seniority,
            tecnologias=tecnologias_norm,
            idiomas=idiomas,
            años_experiencia=años_experiencia,
            disponibilidad=disponibilidad,
            tipo_disponibilidad=tipo_disponibilidad,
            salario_deseado=salario_deseado,
            fuente_cv=cv_filename,
            fuente_rol=rol_filename,
            estado="nuevo",
            prioridad="media",
            fecha_registro=datetime.now(),
            ultima_actualizacion=datetime.now(),
            raw_json=datos,
        )
    
    @staticmethod
    def _inferir_seniority(datos: Dict[str, Any], tecnologias: List[str]) -> Optional[str]:
        """Infiere el seniority basándose en años de experiencia y contexto"""
        experiencias = datos.get("experiencia", []) or []
        
        # Contar años totales aproximados
        años_totales = 0
        for exp in experiencias:
            # Buscar patrones de años en las fechas
            fecha_inicio = str(exp.get("fecha_inicio", ""))
            fecha_fin = str(exp.get("fecha_fin", ""))
            
            # Heurística simple: si tiene fechas, sumar
            if fecha_inicio and fecha_fin:
                try:
                    inicio = int(fecha_inicio.split("-")[0]) if "-" in fecha_inicio else int(fecha_inicio[:4])
                    fin = int(fecha_fin.split("-")[0]) if "-" in fecha_fin else int(fecha_fin[:4])
                    años_totales += max(0, fin - inicio)
                except:
                    pass
        
        # Buscar palabras clave en títulos y descripciones
        texto_completo = str(datos).lower()
        
        # Keywords para diferentes seniorities
        senior_keywords = ["senior", "lead", "architect", "principal", "director", "jefe", "líder"]
        mid_keywords = ["semi-senior", "semi senior", "pleno", "mid-level", "mid level"]
        junior_keywords = ["junior", "trainee", "practicante", "becario", "entry-level"]
        
        if any(kw in texto_completo for kw in senior_keywords):
            return "Senior"
        elif any(kw in texto_completo for kw in mid_keywords):
            return "Semi-Senior"
        elif any(kw in texto_completo for kw in junior_keywords):
            return "Junior"
        
        # Inferencia por años de experiencia
        if años_totales >= 5:
            return "Senior"
        elif años_totales >= 2:
            return "Semi-Senior"
        elif años_totales > 0:
            return "Junior"
        
        return None
    
    @staticmethod
    def _calcular_años_experiencia(datos: Dict[str, Any]) -> Optional[float]:
        """Calcula años de experiencia total sumando todas las experiencias"""
        experiencias = datos.get("experiencia", []) or []
        años_totales = 0.0
        
        for exp in experiencias:
            fecha_inicio = str(exp.get("fecha_inicio", ""))
            fecha_fin = str(exp.get("fecha_fin", ""))
            
            if fecha_inicio and fecha_fin:
                try:
                    # Extraer año de inicio y fin
                    if "-" in fecha_inicio:
                        inicio = int(fecha_inicio.split("-")[0])
                    else:
                        inicio = int(fecha_inicio[:4])
                    
                    if "actual" in fecha_fin.lower() or "presente" in fecha_fin.lower():
                        fin = datetime.now().year
                    elif "-" in fecha_fin:
                        fin = int(fecha_fin.split("-")[0])
                    else:
                        fin = int(fecha_fin[:4])
                    
                    años = max(0, fin - inicio)
                    años_totales += años
                except:
                    pass
        
        return años_totales if años_totales > 0 else None
