# 🚀 Guía Rápida de Inicio - CV Formatter Enhanced

## ⚡ Instalación Rápida (5 minutos)

### 1. Requisitos Previos
```bash
# Verificar Python
python --version  # Debe ser 3.8+

# Verificar pip
pip --version
```

### 2. Instalación
```bash
# Extraer el ZIP
unzip cv-formatter-enhanced.zip
cd cv-formatter-enhanced

# Instalar dependencias
pip install -r requirements.txt

# Copiar configuración de ejemplo
cp .env.example .env
```

### 3. Configuración Mínima

Edita el archivo `.env` con tu editor favorito:

```env
# OBLIGATORIO - Obtén tu API key en https://platform.openai.com/api-keys
OPENAI_API_KEY=sk-proj-tu-api-key-aqui

# ALMACENAMIENTO - Elige UNO
STORAGE_BACKEND=airtable

# Para Airtable (más fácil para empezar):
AIRTABLE_TOKEN=tu-token-aqui
AIRTABLE_BASE_ID=tu-base-id-aqui
AIRTABLE_TABLE_NAME=Candidatos
```

### 4. Ejecutar
```bash
python app.py
```

Abre tu navegador en: **http://localhost:8000** 🎉

---

## 📊 Primer Uso

### Paso 1: Ver el Dashboard
1. Accede a `http://localhost:8000`
2. Verás estadísticas (probablemente en cero al inicio)

### Paso 2: Subir tu Primer CV
1. Haz clic en **"📤 Subir Nuevo CV"** o ve a `/upload`
2. Selecciona:
   - **CV en PDF** (del candidato)
   - **Descripción del Rol en TXT** (el puesto que buscas)
3. Haz clic en **"Procesar CV"**
4. Espera 10-30 segundos (depende de OpenAI)
5. Se descargará un ZIP con:
   - `informe.docx` - Informe formateado del CV
   - `email.txt` - Email de presentación generado

### Paso 3: Ver tus Candidatos
1. Ve a **"👥 Ver Todos los Candidatos"** o `/candidates`
2. Verás el candidato recién procesado
3. Haz clic en **"Ver ficha →"** para ver detalles completos

### Paso 4: Buscar y Filtrar
1. En la página de candidatos, usa los filtros:
   - **Búsqueda general**: busca por nombre, email, ubicación
   - **Tecnología**: filtra por tech stack
   - **Seniority**: Junior, Semi-Senior, Senior
   - **Estado**: nuevo, contactado, entrevista, etc.
2. Haz clic en **"🔍 Buscar"**

### Paso 5: Exportar Datos
1. En la página de candidatos (con o sin filtros)
2. Haz clic en **"📥 CSV"** o **"📊 Excel"**
3. Se descargará tu base de datos completa

---

## 🔧 Configuración Avanzada

### Cambiar de Airtable a Google Sheets

1. Sigue la guía en el README para crear credenciales de Google
2. Modifica tu `.env`:
```env
STORAGE_BACKEND=googlesheets
GOOGLE_SHEETS_CREDENTIALS_PATH=./credentials.json
GOOGLE_SHEETS_SPREADSHEET_ID=tu-spreadsheet-id
```

### Usar Notion en lugar de Airtable

1. Crea una integración en Notion
2. Modifica tu `.env`:
```env
STORAGE_BACKEND=notion
NOTION_TOKEN=secret_xxxxx
NOTION_DATABASE_ID=xxxxx
```

---

## 🎨 Personalización Rápida

### Cambiar el Logo
Reemplaza `static/logo.jpg` con tu logo corporativo (formato JPG/PNG)

### Modificar Estados
Edita `models.py` línea ~29:
```python
# estado: "nuevo", "contactado", "entrevista", "descartado", "contratado"
```

---

## 🐛 Solución de Problemas Comunes

### "No module named 'xxx'"
```bash
pip install -r requirements.txt --force-reinstall
```

### "OPENAI_API_KEY not found"
Asegúrate de que el archivo `.env` existe y tiene:
```env
OPENAI_API_KEY=sk-proj-...
```

### "Connection error to Airtable"
- Verifica tu token en https://airtable.com/create/tokens
- Verifica tu Base ID en la URL de Airtable

### El CV no se procesa bien
- Asegúrate de que el PDF sea legible (no escaneado mal)
- Verifica que tengas saldo en tu cuenta de OpenAI

---

## 📱 Uso de la API

### Listar candidatos con Python
```python
import requests

response = requests.get(
    "http://localhost:8000/api/candidates",
    params={"tecnologia": "Python", "limit": 10}
)
candidatos = response.json()["candidates"]
```

### Obtener estadísticas
```python
import requests

stats = requests.get("http://localhost:8000/api/stats").json()
print(f"Total: {stats['total_candidatos']}")
print(f"Top tech: {stats['top_10_tecnologias']}")
```

---

## 🚀 Despliegue con Docker

```bash
# Construir imagen
docker build -t cv-formatter .

# Ejecutar contenedor
docker run -p 8000:8000 --env-file .env cv-formatter
```

O usa docker-compose:
```bash
docker-compose up
```

---

## 📞 Ayuda

Si tienes problemas:
1. Revisa el `README.md` completo
2. Revisa los logs de la consola
3. Verifica que todas las credenciales sean correctas

---

## ✅ Checklist de Configuración

- [ ] Python 3.8+ instalado
- [ ] Dependencias instaladas (`pip install -r requirements.txt`)
- [ ] Archivo `.env` creado y configurado
- [ ] OpenAI API key válida con saldo
- [ ] Backend de almacenamiento configurado (Airtable/Sheets/Notion)
- [ ] Logo corporativo en `static/logo.jpg`
- [ ] Aplicación ejecutándose en http://localhost:8000

¡Listo! 🎉 Ya puedes empezar a gestionar CVs de forma profesional.
