# 101_SpecLab — Asistente para definir productos de software

Laboratorio 3 de Procesamiento del Lenguaje Natural (Máster en IA, U-tad).
Autor: **Eric Kowalski Zaremba**.

SpecLab es un asistente conversacional hecho con **Streamlit + LangChain + Pydantic + ChromaDB**
que convierte una idea vaga de aplicación en dos documentos:

- **PRD** (`PRD.md`): introducción, objetivos, casos de uso, historias de usuario con criterios de aceptación y aspectos pendientes.
- **Documento técnico** (`docu_tech.md`): contexto y restricciones, tecnologías (confirmada / propuesta / pendiente), organización e integración, reglas de desarrollo, fuentes del corpus y decisiones pendientes.
- **Opcional:** exportación de las historias de usuario a CSV para importar en Jira (`historias_usuario.csv`).

Partimos de la plantilla del profesor (`RicardoMoya/101_SpecLab_template`): se han mantenido los módulos, los prompts base, el corpus y la configuración, y se han completado los `TODO`.

- **App desplegada:** https://speclab-erickowalski.streamlit.app
- **Vídeo:** _(enlace al vídeo)_

## Cómo ejecutarlo

Requisitos: Python 3.10+ y una API key gratuita de Google AI Studio (Gemini).

```bash
git clone <este repositorio>
cd 101_SpecLab
python -m venv .venv
source .venv/bin/activate          # en Windows: .venv\Scripts\activate
pip install -r requirements.txt

# 1. Indexar el corpus en ChromaDB (crea la carpeta chroma_db/)
export GOOGLE_API_KEY="tu_clave"   # en Windows: set GOOGLE_API_KEY=tu_clave
python indexador.py

# 2. Lanzar la aplicación
streamlit run app.py
```

La API key **no está en el repositorio**. Se puede introducir de tres formas:

1. En la barra lateral de la app (campo de contraseña, solo vive en la sesión). Este campo solo aparece si no hay una clave configurada en el servidor.
2. Como variable de entorno `GOOGLE_API_KEY`.
3. En `.streamlit/secrets.toml` (`GOOGLE_API_KEY = "..."`) o en los *Secrets* de Streamlit Community Cloud. Este fichero está en `.gitignore`.

Si no existe la base documental, la app lo indica y ofrece el botón **«Indexar corpus»** en la barra lateral, que ejecuta el mismo indexador. Así la app desplegada funciona aunque `chroma_db/` no esté en el repositorio.

## Estructura

| Archivo | Responsabilidad |
|---|---|
| `app.py` | Interfaz Streamlit, estado de sesión, fases y coordinación de acciones. |
| `config.py` | Rutas y parámetros (modelos, `SEARCH_K`, tamaño de lote...). |
| `esquemas.py` | Modelos Pydantic `PRD` y `DocumentoTecnico` con validaciones. |
| `prompts.py` | Plantillas de las cadenas (conversación, PRD, consultas RAG, documento técnico). |
| `cadenas.py` | Cadenas LCEL: conversación, generación estructurada y consultas al corpus. |
| `indexador.py` | Carga el corpus Markdown con Unstructured, genera embeddings y lo guarda en ChromaDB. |
| `rag.py` | Recuperación de documentos y procedencia desde ChromaDB. |
| `exportadores.py` | Conversión determinista a Markdown y CSV (sin LLM). |
| `corpus/` | 46 fichas técnicas del profesor (10 áreas). |
| `ejemplos/` | Salidas reales generadas con la app desplegada (conversación, PRD, documento técnico y CSV). |

## Flujo del asistente

Hay **un único asistente y un único hilo**. No hay agentes ni LangGraph: Python decide la fase y qué cadena se ejecuta.

```
Usuario ──► chat (fase "producto") ──► CONVERSACION_PRODUCTO_PROMPT | llm
              │  botón «Generar PRD»
              ▼
           PRD_PROMPT | llm.with_structured_output(PRD)  ──► Pydantic valida ──► PRD.md + CSV
              │  botón «Pasar a preferencias técnicas»
              ▼
         chat (fase "tecnica") ──► CONVERSACION_TECNICA_PROMPT | llm   (se guardan las preferencias)
              │  botón «Generar documento técnico»
              ▼
   CONSULTAS_RAG_PROMPT | llm ──► consultas ──► ChromaDB (k=3 por consulta, sin repetir fuentes)
              ▼
   DOCUMENTO_TECNICO_PROMPT | llm.with_structured_output(DocumentoTecnico) ──► docu_tech.md
```

### Historial y estado

- `st.session_state.mensajes` guarda todo el hilo; antes de cada llamada se convierte a `HumanMessage`/`AIMessage` y se pasa por `MessagesPlaceholder("historial")`.
- También se guardan la fase, las preferencias técnicas, los documentos validados (objeto Pydantic + Markdown), sus versiones, las fuentes recuperadas y los avisos de error.
- **Correcciones:** si después de generar el PRD el usuario pide un cambio en el chat, el PRD se marca como *pendiente*. Al regenerarlo se le pasa el PRD anterior para que conserve lo ya acordado y aplique solo los cambios. Si el PRD cambia, el documento técnico se marca como pendiente de actualizar. Lo mismo ocurre con las preferencias técnicas y el documento técnico.

### Validación y errores

- Las salidas estructuradas se validan con Pydantic: formato `CU-01`/`HU-01`, identificadores no repetidos, cada historia apunta a un caso de uso existente, fórmula «Como..., quiero..., para...», al menos un criterio de aceptación y estado de cada tecnología en `confirmada | propuesta | pendiente`.
- Si la salida no es válida (`ValidationError`, `OutputParserException`), la app muestra el error y **conserva la última versión válida**. Las descargas siempre usan los documentos guardados en el estado, sin volver a llamar al modelo.
- Las fuentes que el modelo cite y que no se hayan recuperado del corpus se descartan y se anotan como decisión pendiente. Si no hay fuentes, se indica que el corpus no aporta información suficiente.
- También se avisa si falta la API key, si no hay base documental o si falla el proveedor.

### Cuándo se consulta el RAG

Solo al pulsar **«Generar documento técnico»**. La conversación y el PRD no consultan el corpus. Con las preferencias técnicas, una cadena genera de 2 a 5 consultas cortas (por ejemplo, «Flask API REST», «PostgreSQL ORM migraciones», «integración Flask PostgreSQL»). Se recuperan los documentos más parecidos y se pasan como contexto con su procedencia (`Fuente: 02_backend/flask.md`). La pestaña **«Fuentes RAG»** muestra las consultas y los documentos recuperados.

### Indexación

Como indica la plantilla, cada Markdown se indexa como **un documento completo, sin fragmentación**: `UnstructuredMarkdownLoader(mode="single")`, embeddings `gemini-embedding-001` y colección `speclab` en ChromaDB, en lotes de 8 (si la capa gratuita devuelve 429 se espera un minuto y se reintenta el lote). En los metadatos se guarda la procedencia (`source`, `area`, `title`) y el id del documento es su ruta, de forma que la fuente se puede identificar siempre.

## Exportación a Jira (opcional)

El CSV (`historias_usuario.csv`) tiene una fila por historia:

| Columna CSV | Campo de Jira | Contenido |
|---|---|---|
| `Summary` | Summary | `HU-01. Título` |
| `Issue Type` | Issue Type | `Story` |
| `Description` | Description | Enunciado, caso de uso y criterios de aceptación |
| `Labels` | Labels | `speclab` |
| `Story ID` | Campo personalizado de texto (o *Don't map*) | `HU-01` |
| `Use Case` | Campo personalizado / Component (o *Don't map*) | `CU-01` |

Para importarlo: Jira → *Settings* (o el menú del proyecto) → **System → External system import → CSV**. Se sube el fichero con codificación UTF-8 y separador coma, se elige el proyecto y se mapean las columnas como en la tabla. El identificador y el caso de uso aparecen también dentro de `Summary` y `Description`, así que la relación HU ↔ CU se conserva aunque no se mapeen las dos últimas columnas.

## Comprobaciones realizadas

- Recorrido completo: idea vaga → preguntas de aclaración → PRD → corrección del PRD → preferencias técnicas → documento técnico con RAG → descargas.
- Errores: sin API key, sin base documental y salida estructurada no válida (la app conserva la versión anterior).
- Ejemplos reales generados en la carpeta `ejemplos/`.
