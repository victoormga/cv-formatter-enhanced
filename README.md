# 🚀 CV Formatter Web - Enhanced

Sistema avanzado de gestión y procesamiento de CVs con múltiples backends de almacenamiento, búsqueda avanzada y exportación de datos.

## ✨ Características

### Fase 1 - Procesamiento Básico ✅
- ✅ Extracción de texto de PDFs con OCR
- ✅ Análisis inteligente con GPT (OpenAI API)
- ✅ Generación automática de informes DOCX
- ✅ Creación de emails de presentación
- ✅ Descarga de resultados en ZIP

### Fase 2 - Automatización y Almacenamiento ✅
- ✅ **Multi-backend de almacenamiento:**
  - Airtable
  - Google Sheets
  - Notion
- ✅ Inferencia automática de seniority
- ✅ Cálculo de años de experiencia
- ✅ Extracción mejorada de tecnologías e idiomas
- ✅ Sistema de estados y seguimiento

### Fase 3 - Base de Datos Viva ✅
- ✅ **Dashboard con estadísticas:**
  - Total de candidatos
  - Distribución por seniority
  - Top 10 tecnologías
  - Estados de candidatos
- ✅ **Búsqueda avanzada multicriterio:**
  - Búsqueda general (nombre, email, ubicación)
  - Filtros por tecnología
  - Filtros por idioma
  - Filtros por seniority
  - Filtros por estado
  - Filtro por años mínimos de experiencia
- ✅ **Exportación de datos:**
  - CSV con filtros aplicados
  - Excel con formato profesional
- ✅ **API REST completa:**
  - `/api/candidates` - Lista de candidatos
  - `/api/candidates/{id}` - Detalle de candidato
  - `/api/stats` - Estadísticas generales
- ✅ **Sistema de seguimiento:**
  - Estados: nuevo, contactado, entrevista, contratado, descartado
  - Prioridades: alta, media, baja
  - Tags personalizables
  - Notas por candidato

## 📋 Requisitos Previos

- Python 3.8+
- Cuenta de OpenAI con API Key
- Al menos uno de los siguientes:
  - Cuenta de Airtable
  - Cuenta de Google con acceso a Google Sheets API
  - Cuenta de Notion

## 🔧 Instalación

### 1. Clonar el repositorio

```bash
git clone <tu-repo>
cd cv-formatter-enhanced
```

### 2. Instalar dependencias

```bash
pip install -r requirements.txt
```

### 3. Configurar variables de entorno

Copia el archivo `.env.example` a `.env` y configura tus credenciales:

```bash
cp .env.example .env
```

Edita el archivo `.env` con tus credenciales (ver sección de Configuración).

### 4. Ejecutar la aplicación

```bash
python app.py
```

La aplicación estará disponible en `http://localhost:8000`

## ⚙️ Configuración

### Variables de Entorno Básicas

```env
# OpenAI
OPENAI_API_KEY=tu-api-key-de-openai

# Logo corporativo (opcional, por defecto usa /static/logo.jpg)
LOGO_PATH=./static/logo.jpg

# Puerto (opcional, por defecto 8000)
PORT=8000
```

### Configuración de Almacenamiento

Elige **UNO** de los siguientes backends:

#### Opción 1: Airtable (por defecto)

```env
STORAGE_BACKEND=airtable
AIRTABLE_TOKEN=tu-token-de-airtable
AIRTABLE_BASE_ID=tu-base-id
AIRTABLE_TABLE_NAME=Candidatos  # Opcional, por defecto "Candidatos"
```

**Estructura de la tabla de Airtable:**
- ID (Single line text)
- Nombre (Single line text)
- Email (Email)
- Teléfono (Phone number)
- Ubicación (Single line text)
- Rol objetivo (Single line text)
- Seniority (Single select: Junior, Semi-Senior, Senior)
- Tecnologías (Long text)
- Idiomas (Long text)
- Años experiencia (Number)
- Disponibilidad (Single line text)
- Salario deseado (Single line text)

#### Opción 2: Google Sheets

```env
STORAGE_BACKEND=googlesheets
GOOGLE_SHEETS_CREDENTIALS_PATH=./credentials.json
GOOGLE_SHEETS_SPREADSHEET_ID=tu-spreadsheet-id
GOOGLE_SHEETS_SHEET_NAME=Candidatos  # Opcional, por defecto "Candidatos"
```

**Pasos para configurar Google Sheets:**

1. Ir a [Google Cloud Console](https://console.cloud.google.com/)
2. Crear un nuevo proyecto o seleccionar uno existente
3. Habilitar Google Sheets API
4. Crear credenciales de Service Account
5. Descargar el archivo JSON de credenciales y guardarlo como `credentials.json`
6. Compartir tu hoja de cálculo con el email del service account (se encuentra en el JSON)

#### Opción 3: Notion

```env
STORAGE_BACKEND=notion
NOTION_TOKEN=tu-token-de-notion
NOTION_DATABASE_ID=tu-database-id
```

**Pasos para configurar Notion:**

1. Ir a [Notion Integrations](https://www.notion.so/my-integrations)
2. Crear una nueva integración
3. Copiar el "Internal Integration Token"
4. Crear una base de datos en Notion con las siguientes propiedades:
   - ID (Text)
   - Nombre (Title)
   - Apellidos (Text)
   - Email (Email)
   - Teléfono (Phone)
   - Ubicación (Text)
   - Rol objetivo (Text)
   - Seniority (Select)
   - Tecnologías (Multi-select)
   - Idiomas (Text)
   - Años experiencia (Number)
   - Disponibilidad (Text)
   - Tipo disponibilidad (Select)
   - Salario deseado (Text)
5. Compartir la base de datos con tu integración

## 📊 Uso

### 1. Dashboard Principal

Accede a `http://localhost:8000` para ver:
- Estadísticas generales de candidatos
- Top 10 tecnologías más demandadas
- Distribución por seniority
- Estados de candidatos

### 2. Subir un CV

1. Ir a `/upload` o hacer clic en "Subir Nuevo CV"
2. Seleccionar archivo PDF del CV
3. Seleccionar archivo TXT con la descripción del rol
4. (Opcional) Subir plantilla de email en PDF
5. Hacer clic en "Procesar"

El sistema:
- Extraerá automáticamente el texto del CV
- Lo analizará con GPT para estructurar la información
- Lo guardará en la base de datos configurada
- Generará un informe DOCX y un email
- Descargará un ZIP con los resultados

### 3. Buscar Candidatos

En `/candidates` puedes:
- Usar búsqueda general (busca en nombre, email, ubicación, etc.)
- Filtrar por tecnología específica
- Filtrar por idioma
- Filtrar por seniority
- Filtrar por estado
- Filtrar por años mínimos de experiencia
- **Exportar resultados filtrados** a CSV o Excel

### 4. Ver Detalle de Candidato

Haz clic en "Ver ficha" de cualquier candidato para ver:
- Información completa de contacto
- Todas las tecnologías dominadas
- Idiomas con niveles
- Experiencia profesional detallada
- Estados y prioridades
- Tags y notas

### 5. API REST

Puedes integrar con otras aplicaciones usando la API:

#### Listar candidatos
```bash
GET /api/candidates?tecnologia=Python&seniority=Senior&limit=50
```

#### Obtener candidato específico
```bash
GET /api/candidates/{candidate_id}
```

#### Estadísticas generales
```bash
GET /api/stats
```

Respuesta ejemplo:
```json
{
  "total_candidatos": 150,
  "por_seniority": {
    "Junior": 45,
    "Semi-Senior": 60,
    "Senior": 45
  },
  "top_10_tecnologias": {
    "Python": 85,
    "JavaScript": 72,
    "React": 65,
    ...
  },
  "por_estado": {
    "nuevo": 50,
    "contactado": 40,
    "entrevista": 30,
    "contratado": 20,
    "descartado": 10
  }
}
```

## 🎨 Personalización

### Modificar Estados

Edita `models.py` para cambiar los estados disponibles:

```python
# estado: "nuevo", "contactado", "entrevista", "descartado", "contratado"
```

### Añadir Campos Personalizados

1. Actualiza `models.py` con el nuevo campo
2. Actualiza el storage correspondiente (airtable_store.py, googlesheets_store.py, notion_store.py)
3. Actualiza los templates HTML si es necesario

### Cambiar Estilos

Los estilos están inline en los templates HTML dentro de `templates/`. Puedes:
- Modificar colores en cada `<style>` block
- Crear un archivo CSS global en `/static/styles.css`
- Usar un framework CSS como Tailwind o Bootstrap

## 🔒 Seguridad

- **Nunca** commitear el archivo `.env` con credenciales
- Usar HTTPS en producción
- Configurar CORS apropiadamente si usas la API desde frontend externo
- Validar y sanitizar inputs de usuario
- Rotar claves API periódicamente

## 🐛 Troubleshooting

### Error: "OPENAI_API_KEY not found"
- Asegúrate de haber configurado la variable `OPENAI_API_KEY` en el `.env`
- Verifica que tengas saldo en tu cuenta de OpenAI

### Error al conectar con Airtable/Google Sheets/Notion
- Verifica que las credenciales sean correctas
- Para Google Sheets, asegúrate de haber compartido la hoja con el service account
- Para Notion, verifica que la base de datos esté compartida con la integración

### Los CVs no se procesan correctamente
- Verifica que el PDF sea legible (no escaneado con mala calidad)
- Asegúrate de que el archivo TXT del rol tenga contenido válido
- Revisa los logs de la consola para ver errores específicos

### Exportación a Excel no funciona
- Instala openpyxl: `pip install openpyxl`
- Verifica permisos de escritura en el directorio temporal

## 📝 To-Do / Mejoras Futuras

- [ ] Procesamiento batch de múltiples CVs
- [ ] Background jobs con Celery
- [ ] Interfaz de actualización de candidatos desde la web
- [ ] Sistema de notificaciones por email
- [ ] Comparación de candidatos side-by-side
- [ ] Matching automático CV-Rol con scoring
- [ ] Generación de reportes PDF personalizables
- [ ] Autenticación y roles de usuario
- [ ] Historial de cambios por candidato
- [ ] Dashboard analítico con gráficos interactivos

## 🤝 Contribuciones

Las contribuciones son bienvenidas! Por favor:

1. Fork el proyecto
2. Crea una branch para tu feature (`git checkout -b feature/AmazingFeature`)
3. Commit tus cambios (`git commit -m 'Add some AmazingFeature'`)
4. Push a la branch (`git push origin feature/AmazingFeature`)
5. Abre un Pull Request

## 📄 Licencia

Este proyecto es privado. Todos los derechos reservados.

## 👤 Autor

Desarrollado por Víctor para el proyecto FormattedCV.

## 📞 Soporte

Para soporte o consultas, contactar a: [tu-email@ejemplo.com]
