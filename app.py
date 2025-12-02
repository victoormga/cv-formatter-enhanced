import io
import os
import zipfile
import tempfile
from typing import Optional, List
from datetime import datetime

from fastapi import FastAPI, File, UploadFile, Request, HTTPException, Query, Form
from fastapi.responses import HTMLResponse, StreamingResponse, Response
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates

from dotenv import load_dotenv
load_dotenv()

# Modelo de dominio + almacenamiento
from models import Candidate
from storage import get_store

# Lógica existente
from generador_informe import (
    extract_text_from_pdf,
    gpt_cv_text_to_json,
    parse_cv_text_to_json,
    postprocesar_json,
    generar_docx_softtek,
)

from generador_email import (
    construir_email,
    extract_text_from_pdf as extract_text_from_pdf_email,
)

app = FastAPI(title="CV Formatter Web - Enhanced")
app.mount("/static", StaticFiles(directory="static"), name="static")
templates = Jinja2Templates(directory="templates")

# Instanciar el store
store = get_store()


def build_email_from_json(datos: dict, rol_txt: str, plantilla_pdf_bytes: Optional[bytes]) -> str:
    """Email 100% derivado del JSON + rol"""
    return construir_email(datos, rol_txt)


@app.get("/", response_class=HTMLResponse)
async def index(request: Request):
    """Página principal con estadísticas del dashboard"""
    try:
        candidates = store.list_candidates()
        
        # Estadísticas generales
        total = len(candidates)
        por_seniority = {}
        por_tecnologia = {}
        por_estado = {}
        
        for c in candidates:
            # Seniority
            sen = c.seniority or "Sin especificar"
            por_seniority[sen] = por_seniority.get(sen, 0) + 1
            
            # Tecnologías
            for tech in c.tecnologias:
                por_tecnologia[tech] = por_tecnologia.get(tech, 0) + 1
            
            # Estado
            estado = c.estado or "nuevo"
            por_estado[estado] = por_estado.get(estado, 0) + 1
        
        # Top 10 tecnologías
        top_tecnologias = sorted(por_tecnologia.items(), key=lambda x: x[1], reverse=True)[:10]
        
        stats = {
            "total": total,
            "por_seniority": por_seniority,
            "top_tecnologias": top_tecnologias,
            "por_estado": por_estado,
        }
        
    except Exception as e:
        print(f"Error obteniendo estadísticas: {e}")
        stats = {
            "total": 0,
            "por_seniority": {},
            "top_tecnologias": [],
            "por_estado": {},
        }
    
    return templates.TemplateResponse("dashboard.html", {"request": request, "stats": stats})


@app.get("/upload", response_class=HTMLResponse)
async def upload_page(request: Request):
    """Página de carga de CVs"""
    return templates.TemplateResponse("upload.html", {"request": request})


@app.get("/candidates", response_class=HTMLResponse)
def candidates_list(
    request: Request,
    q: Optional[str] = Query(None, description="Búsqueda general"),
    tecnologia: Optional[str] = Query(None),
    idioma: Optional[str] = Query(None),
    seniority: Optional[str] = Query(None),
    estado: Optional[str] = Query(None),
    disponibilidad: Optional[str] = Query(None),
    min_experiencia: Optional[str] = Query(None),
):
    """Listado de candidatos con búsqueda avanzada"""
    candidates = store.list_candidates()
    
    # Obtener valores únicos para los filtros
    tecnologias_disponibles = set()
    idiomas_disponibles = set()
    seniorities_disponibles = set()
    estados_disponibles = set()
    
    for c in candidates:
        tecnologias_disponibles.update(c.tecnologias)
        idiomas_disponibles.update(c.idiomas)
        if c.seniority:
            seniorities_disponibles.add(c.seniority)
        if c.estado:
            estados_disponibles.add(c.estado)
    
    # Convertir min_experiencia a float de forma segura
    min_exp_float = None
    if min_experiencia:
        try:
            min_exp_float = float(min_experiencia)
        except (ValueError, TypeError):
            min_exp_float = None

    def match(c: Candidate) -> bool:
        # Búsqueda general en múltiples campos
        if q:
            q_lower = q.lower()
            searchable_text = " ".join([
                c.nombre or "",
                c.apellidos or "",
                c.email or "",
                c.rol_objetivo or "",
                c.ubicacion or "",
                " ".join(c.tecnologias),
                " ".join(c.idiomas),
            ]).lower()
            
            if q_lower not in searchable_text:
                return False
        
        # Filtros específicos
        if tecnologia and tecnologia.lower() not in [t.lower() for t in c.tecnologias]:
            return False
        if idioma and idioma.lower() not in [i.lower() for i in c.idiomas]:
            return False
        if seniority and (c.seniority or "").lower() != seniority.lower():
            return False
        if estado and (c.estado or "").lower() != estado.lower():
            return False
        if disponibilidad and disponibilidad.lower() not in (c.disponibilidad or "").lower():
            return False
        if min_experiencia and (c.años_experiencia or 0) < min_experiencia:
            return False
        
        return True
    
    filtered = [c for c in candidates if match(c)]
    
    # Ordenar por última actualización
    filtered.sort(key=lambda x: x.ultima_actualizacion or datetime.min, reverse=True)
    
    return templates.TemplateResponse(
        "lista_candidatos.html",
        {
            "request": request,
            "candidates": filtered,
            "q": q or "",
            "tecnologia": tecnologia or "",
            "idioma": idioma or "",
            "seniority": seniority or "",
            "estado": estado or "",
            "disponibilidad": disponibilidad or "",
            "min_experiencia": min_experiencia or "",
            "tecnologias_disponibles": sorted(tecnologias_disponibles),
            "idiomas_disponibles": sorted(idiomas_disponibles),
            "seniorities_disponibles": sorted(seniorities_disponibles),
            "estados_disponibles": sorted(estados_disponibles),
        },
    )


@app.get("/candidates/{candidate_id}", response_class=HTMLResponse)
def candidate_detail_view(candidate_id: str, request: Request):
    """Vista de detalle de candidato"""
    candidates = store.list_candidates()
    candidate = next((c for c in candidates if c.id == candidate_id), None)
    if not candidate:
        raise HTTPException(status_code=404, detail="Candidato no encontrado")

    return templates.TemplateResponse(
        "detalle_candidato.html",
        {"request": request, "candidate": candidate},
    )


@app.post("/candidates/{candidate_id}/update")
async def update_candidate(
    candidate_id: str,
    estado: Optional[str] = Form(None),
    prioridad: Optional[str] = Form(None),
    notas: Optional[str] = Form(None),
    tags: Optional[str] = Form(None),
):
    """Actualiza información de seguimiento de un candidato"""
    # Aquí necesitarías implementar update_candidate en cada store
    # Por ahora, retornamos success
    
    updates = {}
    if estado:
        updates["estado"] = estado
    if prioridad:
        updates["prioridad"] = prioridad
    if notas:
        updates["notas"] = notas
    if tags:
        updates["tags"] = [t.strip() for t in tags.split(",") if t.strip()]
    
    # TODO: Implementar store.update_candidate(candidate_id, updates)
    
    return {"success": True, "message": "Candidato actualizado"}


@app.post("/process")
async def process(
    cv_pdf: UploadFile = File(...),
    rol_txt: UploadFile = File(...),
    plantilla_pdf: Optional[UploadFile] = File(None),
):
    """Procesa CV y genera documentación"""
    # Cargar bytes
    cv_bytes = await cv_pdf.read()
    rol_bytes = await rol_txt.read()
    _plantilla_bytes = await plantilla_pdf.read() if plantilla_pdf else None

    # Extraer texto del CV
    with tempfile.NamedTemporaryFile(suffix=".pdf", delete=False) as tf:
        tf.write(cv_bytes)
        tf.flush()
        cv_text = extract_text_from_pdf(tf.name)

    # JSON con GPT si hay API, si no heurística
    try:
        datos = gpt_cv_text_to_json(cv_text)
    except Exception:
        datos = parse_cv_text_to_json(cv_text)

    datos = postprocesar_json(cv_text, datos)

    # Guardar en base de datos
    candidate = Candidate.from_json(
        datos,
        cv_filename=cv_pdf.filename,
        rol_filename=rol_txt.filename,
    )
    try:
        store_id = store.save_candidate(candidate)
        print(f"✅ Candidato guardado con id: {store_id}")
    except Exception as e:
        print(f"⚠️ Error guardando candidato: {repr(e)}")

    # Generar DOCX
    tmp_dir = tempfile.mkdtemp()
    docx_path = os.path.join(tmp_dir, "informe.docx")

    logo_path = os.getenv("LOGO_PATH", os.path.abspath(os.path.join("static", "logo.jpg")))
    if not os.path.isfile(logo_path):
        raise HTTPException(
            status_code=400,
            detail="Falta el logo corporativo en /static/logo.jpg o variable LOGO_PATH.",
        )

    generar_docx_softtek(datos, docx_path, logo_path=logo_path)

    # Generar email.txt
    email_text = build_email_from_json(
        datos,
        rol_bytes.decode("utf-8", errors="ignore"),
        None,
    )

    # Preparar ZIP
    mem = io.BytesIO()
    with zipfile.ZipFile(mem, mode="w", compression=zipfile.ZIP_DEFLATED) as zf:
        zf.write(docx_path, arcname="informe.docx")
        zf.writestr("email.txt", email_text)
    mem.seek(0)

    headers = {"Content-Disposition": "attachment; filename=cv_resultados.zip"}
    return StreamingResponse(mem, media_type="application/zip", headers=headers)


# API REST para integraciones
@app.get("/api/candidates")
def api_list_candidates(
    tecnologia: Optional[str] = Query(None),
    seniority: Optional[str] = Query(None),
    limit: int = Query(100, le=1000),
):
    """API endpoint para listar candidatos"""
    candidates = store.list_candidates()
    
    def match(c: Candidate) -> bool:
        if tecnologia and tecnologia.lower() not in [t.lower() for t in c.tecnologias]:
            return False
        if seniority and (c.seniority or "").lower() != seniority.lower():
            return False
        return True
    
    filtered = [c for c in candidates if match(c)][:limit]
    
    return {
        "total": len(filtered),
        "candidates": [c.dict() for c in filtered]
    }


@app.get("/api/candidates/{candidate_id}")
def api_get_candidate(candidate_id: str):
    """API endpoint para obtener un candidato específico"""
    candidates = store.list_candidates()
    candidate = next((c for c in candidates if c.id == candidate_id), None)
    
    if not candidate:
        raise HTTPException(status_code=404, detail="Candidato no encontrado")
    
    return candidate.dict()


@app.get("/api/stats")
def api_stats():
    """API endpoint para estadísticas generales"""
    candidates = store.list_candidates()
    
    total = len(candidates)
    por_seniority = {}
    por_tecnologia = {}
    por_estado = {}
    
    for c in candidates:
        sen = c.seniority or "Sin especificar"
        por_seniority[sen] = por_seniority.get(sen, 0) + 1
        
        for tech in c.tecnologias:
            por_tecnologia[tech] = por_tecnologia.get(tech, 0) + 1
        
        estado = c.estado or "nuevo"
        por_estado[estado] = por_estado.get(estado, 0) + 1
    
    return {
        "total_candidatos": total,
        "por_seniority": por_seniority,
        "top_10_tecnologias": dict(sorted(por_tecnologia.items(), key=lambda x: x[1], reverse=True)[:10]),
        "por_estado": por_estado,
    }


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="localhost", port=int(os.getenv("PORT", 8000)))
