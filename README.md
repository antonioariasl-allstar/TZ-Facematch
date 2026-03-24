# TZ-Facematch

Sistema forense de búsqueda por similitud facial.

**Versión objetivo:** v1.0  
**Estado:** Implementación en curso  
**Colaboradores:** Claude (Anthropic) · ChatGPT (OpenAI) · Usuario  
**Última actualización:** Marzo 2026

---

## ¿Qué es TZ-Facematch?

TZ-Facematch permite a un perito forense cargar una imagen de consulta y encontrar rostros similares dentro de un banco de imágenes previamente indexado.

El sistema combina:
- **Búsqueda por embedding facial** (similitud coseno, normalización L2)
- **Re-ranking heurístico por atributos** ajustables por el perito
- **Trazabilidad forense completa** — registro inmutable de cada decisión

---

## Stack Técnico

| Capa | Tecnología |
|------|-----------|
| Frontend | React |
| Backend | Python + FastAPI |
| Motor facial | InsightFace + ArcFace (buffalo_l) |
| Embeddings | 512 dimensiones · normalización L2 · similitud coseno |
| Base de datos | PostgreSQL + pgvector |
| Validación | Pydantic v2 |
| Pruebas | pytest |

---

## Decisiones Inmutables v1

Estas decisiones están cerradas y no cambian en v1. Cualquier modificación implica reindexar el banco completo.

| Decisión | Valor fijado |
|----------|-------------|
| Motor facial | InsightFace + ArcFace |
| Modelo | `buffalo_l` |
| Dimensión de embedding | 512 |
| Métrica de similitud | Coseno |
| Umbral mínimo de similitud | 0.45 |
| Resultados máximos | 20 |
| Atributos en banco | No — solo embeddings y metadata básica |
| Banco indexado | Precondición operativa obligatoria antes de cualquier búsqueda |

---

## Estructura del Proyecto

```
TZ_Facematch/
├── tests/
│   ├── __init__.py
│   └── test_schemas.py          # 9 pruebas de reglas de negocio
├── tz_facematch/
│   ├── api/                     # FastAPI (próximo paso)
│   ├── db/                      # PostgreSQL + pgvector (próximo paso)
│   ├── pipeline/                # Pipeline 13 pasos (próximo paso)
│   └── schemas/
│       ├── __init__.py
│       ├── schema_quality.py    # Schema 1 — Calidad
│       ├── schema_attributes.py # Schema 2 — Atributos
│       ├── schema_search.py     # Schema 3 — Búsqueda
│       └── schema_audit.py      # Schema 4 — Trazabilidad
├── pyproject.toml
├── requirements.txt
└── README.md
```

---

## 4 Schemas Formales

### Schema 1 — Calidad
Evalúa si un rostro es procesable y con qué nivel de confiabilidad.
- Separa `processable` (puede entrar al pipeline) de `reliability_level` (confianza en resultados)
- `blocking_reason` obligatorio si `processable = false`
- 4 niveles: alta / media / baja / no procesable

### Schema 2 — Atributos
Representa los 8 atributos faciales con dos fuentes de verdad que nunca se mezclan.
- `detected_value` y `confidence` son **inmutables** — ninguna intervención los modifica
- `user_action`: none / use / ignore / force
- Si `user_action = force` → `source` debe ser `user_override` + `reason` obligatorio en Schema 4

**Los 8 atributos:**

| Atributo | ROI | Valores |
|----------|-----|---------|
| beard | Mandíbula | present / absent / light / unknown |
| mustache | Zona labial superior | present / absent / unknown |
| baldness | Parte superior | none / partial / marked / unknown |
| hair_type | Contorno de cabeza | short / long / curly / unknown |
| eyebrows | Zona ocular | thick / thin / normal / unknown |
| age | Rostro completo | young / adult / senior |
| gender | Rostro completo | male / female / unknown |
| face_shape | Contorno facial | oval / square / round / unknown |

### Schema 3 — Búsqueda
Congela la ejecución real de una búsqueda.
- `attributes_snapshot` inmutable una vez ejecutada
- `participation_in_reranking`: used_in_reranking / ignored / forced_by_user / not_applied
- `attribute_adjustment_score`: ajuste heurístico de query, **no** comparación atributo-candidato
- **El banco NO almacena atributos en v1** — solo embeddings y metadata básica

### Schema 4 — Trazabilidad
Registro forense completo, reconstruible y defendible en contexto judicial.
- `image_hash` garantiza integridad de la imagen auditada
- `user_interventions`: cada `force` registrado con `previous_state`, `new_state` y `reason` obligatorio
- Inmutabilidad total: cualquier cambio genera nuevo `audit_id`

---

## 14 Reglas Técnicas de Implementación v1

### Críticas (R1–R7)

| Regla | Descripción |
|-------|-------------|
| R1 | Normalización L2 obligatoria + cosine similarity |
| R2 | Unidad de análisis = rostro, no imagen |
| R3 | Banco SIN atributos en v1 — re-ranking heurístico únicamente |
| R4 | Versionado obligatorio de embeddings — versiones distintas no son comparables |
| R5 | face_not_detected → processable=false → search blocked |
| R6 | Pipeline de 13 pasos en orden obligatorio |
| R7 | Inmutabilidad total de búsquedas ejecutadas |

### Importantes (R8–R14)

| Regla | Descripción |
|-------|-------------|
| R8 | Umbral similitud = 0.45, fijo en v1 |
| R9 | ROI definido por cada uno de los 8 atributos |
| R10 | PostgreSQL + pgvector desde v1 |
| R11 | Analista NO puede Forzar en v1 |
| R12 | Explicabilidad honesta — heurística, no coincidencia real con candidato |
| R13 | max_results = 20, límite duro en v1 |
| R14 | Banco indexado como precondición operativa |

---

## Pipeline — 13 Pasos Ordenados (R6)

```
01. Detección de rostros
02. Selección de rostro (si aplica)
03. Evaluación de calidad
04. Generación de quality_assessment_id
05. Validación (procesable / no procesable)
06. Extracción de embedding
07. Detección de atributos
08. Evaluación de atributos (usability)
09. Intervención del usuario (opcional)
10. Generación de snapshot
11. Búsqueda por embedding
12. Re-ranking heurístico por atributos de query
13. Generación de resultados
```

---

## Flujo UX — 6 Vistas

| Vista | Descripción |
|-------|-------------|
| 01 Carga | Imagen + drag & drop |
| 02 Análisis | Automático: calidad + atributos |
| 03 Panel | Info + selector de rostro (selección explícita obligatoria) |
| 04 Ajuste | Usar / Ignorar / Forzar atributos |
| 05 Resultados | Score facial + participation_in_reranking |
| 06 Revisión | Comparación lado a lado + historial del caso |

---

## Control del Perito: Usar / Ignorar / Forzar

| Acción | Peso | Descripción |
|--------|------|-------------|
| Usar | 0.10–0.20 | Confirma detección que el sistema ignoraría por cautela |
| Ignorar | 0.00 | Excluye el atributo de la búsqueda |
| Forzar | 0.15 | Afirma por criterio humano aunque no fue detectado con certeza |

**Regla crítica:** Forzar requiere `reason` obligatorio en trazabilidad. El embedding facial siempre domina sobre los atributos.

---

## Estado de Implementación

### ✅ Completado

- [x] Diseño cerrado — 4 schemas, 14 reglas, 8 atributos, flujo UX
- [x] Entorno Python 3.12.8 + venv configurado
- [x] Schema 1 — `schema_quality.py` (Pydantic v2)
- [x] Schema 2 — `schema_attributes.py` (Pydantic v2 + validaciones de negocio)
- [x] Schema 3 — `schema_search.py` (Pydantic v2)
- [x] Schema 4 — `schema_audit.py` (Pydantic v2)
- [x] 9 pruebas pytest — **9/9 passed**
  - `test_quality_valid`
  - `test_quality_not_processable_requires_blocking_reason`
  - `test_quality_not_processable_with_reason`
  - `test_attributes_valid`
  - `test_force_requires_source_user_override`
  - `test_force_with_user_override_valid`
  - `test_ignore_sets_weight_zero`
  - `test_force_intervention_requires_reason`
  - `test_force_intervention_with_reason_valid`

### 🔜 Próximos Pasos

| # | Tarea | Depende de |
|---|-------|-----------|
| 2 | Definición de módulos e interfaces | Schemas ✅ |
| 3 | Setup PostgreSQL + pgvector | R10 |
| 4 | Pipeline de detección (pasos 1–8) | Módulos |
| 5 | Motor de búsqueda + re-ranking heurístico | Pipeline |
| 6 | API REST (FastAPI) | Motor |
| 7 | Frontend React — flujo UX v1 | API |

---

## Instalación

```bash
# Clonar repositorio
git clone https://github.com/antonioariasl-allstar/TZ-Facematch.git
cd TZ-Facematch

# Crear entorno virtual
python -m venv .venv
.venv\Scripts\activate  # Windows

# Instalar dependencias
pip install -e .

# Ejecutar pruebas
pytest tests/test_schemas.py -v
```

---

## Documentos de Diseño

| Documento | Descripción |
|-----------|-------------|
| `TZ-Facematch_Schemas_v2.docx` | Contratos de datos formales + reglas técnicas |
| `TZ-Facematch_Decisiones_v3.docx` | Registro de decisiones de diseño |
| `TZFacematch_Presentacion_Ejecutiva.pptx` | Presentación ejecutiva — 11 slides |
