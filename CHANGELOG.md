# Changelog

Historial de cambios del proyecto CV Formatter Web.

## [2.0.0] - 2024-11-25

### 🎉 Versión Mayor - Mejoras Completas Fase 2 y 3

### Añadido
- ✨ **Dashboard interactivo** con estadísticas visuales
  - Total de candidatos registrados
  - Distribución por seniority
  - Top 10 tecnologías más demandadas
  - Estados de candidatos con badges visuales
  - Acciones rápidas de navegación

- 🔍 **Sistema de búsqueda avanzada**
  - Búsqueda general multicriterio (nombre, email, ubicación, rol)
  - Filtros específicos por tecnología
  - Filtros por idioma
  - Filtros por seniority
  - Filtros por estado
  - Filtro por años mínimos de experiencia
  - Autocompletado en selectores

- 💾 **Multi-backend de almacenamiento**
  - Soporte para Airtable (default)
  - Soporte para Google Sheets con Google API
  - Soporte para Notion Database
  - Configuración flexible vía variable STORAGE_BACKEND

- 📊 **Exportación de datos**
  - Exportación a CSV con encoding UTF-8-BOM
  - Exportación a Excel con formato profesional
  - Aplicación automática de filtros activos
  - Headers con estilo en Excel
  - Ajuste automático de ancho de columnas

- 🔄 **Sistema de seguimiento mejorado**
  - Estados: nuevo, contactado, entrevista, contratado, descartado
  - Prioridades: alta, media, baja
  - Sistema de tags personalizables
  - Campo de notas por candidato
  - Timestamps de registro y actualización

- 🤖 **Análisis inteligente mejorado**
  - Inferencia automática de seniority basada en:
    - Años de experiencia
    - Keywords en títulos y descripciones
    - Patrones de carrera profesional
  - Cálculo automático de años de experiencia totales
  - Extracción mejorada de tecnologías de múltiples fuentes
  - Procesamiento avanzado de idiomas con niveles

- 🌐 **API REST completa**
  - `GET /api/candidates` - Lista de candidatos con filtros
  - `GET /api/candidates/{id}` - Detalle de candidato
  - `GET /api/stats` - Estadísticas generales
  - Respuestas en formato JSON
  - Paginación con parámetro limit

- 🎨 **Interfaz mejorada**
  - Diseño moderno y profesional
  - Paleta de colores consistente
  - Badges visuales para estados y seniorities
  - Cards con sombras y hover effects
  - Responsive design mejorado
  - Feedback visual en formularios
  - Progress bar en carga de CVs

- 📄 **Templates HTML renovados**
  - dashboard.html - Dashboard principal con estadísticas
  - upload.html - Página de carga con feedback visual
  - lista_candidatos.html - Lista con búsqueda avanzada
  - detalle_candidato.html - Vista detallada mejorada

### Mejorado
- ⚡ Modelo de datos `Candidate` expandido con nuevos campos
- 🔧 Sistema de almacenamiento modular y extensible
- 📝 Documentación completa en README.md
- 🛠️ Configuración más flexible con .env.example
- 💻 Código más limpio y modular
- 🎯 Mejor manejo de errores y excepciones

### Corregido
- 🐛 Bug en extracción de tecnologías duplicadas
- 🐛 Error al procesar fechas de experiencia
- 🐛 Problema con encoding en exportación CSV
- 🐛 Inconsistencias en formato de idiomas

## [1.0.0] - 2024-11-20

### Inicial
- 📤 Carga de CVs en PDF
- 🤖 Procesamiento con GPT (OpenAI)
- 📄 Generación de informes DOCX
- ✉️ Creación de emails de presentación
- 💾 Almacenamiento básico en Airtable
- 📋 Lista simple de candidatos
- 🔍 Filtros básicos por tecnología, idioma, seniority

---

## Próximas Versiones Planeadas

### [2.1.0] - Planeado
- [ ] Procesamiento batch de múltiples CVs
- [ ] Background jobs con Celery
- [ ] Interfaz de actualización inline
- [ ] Sistema de notificaciones

### [3.0.0] - Planeado
- [ ] Autenticación y roles de usuario
- [ ] Comparación de candidatos
- [ ] Matching automático CV-Rol
- [ ] Dashboard analítico con gráficos D3.js
