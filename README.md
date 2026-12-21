# 101_SpecLab

Laboratorio 3 de Procesamiento del Lenguaje Natural (Máster en IA, U-tad).
Autor: Eric Kowalski Zaremba.

Asistente hecho con Streamlit, LangChain, Pydantic y ChromaDB que ayuda a definir una aplicación y genera dos documentos:

- `PRD.md`: introducción, objetivos, casos de uso e historias de usuario.
- `docu_tech.md`: documento técnico usando las fichas del corpus (RAG).
- Opcional: `historias_usuario.csv` para importar las historias en Jira.

Partimos de la plantilla del profesor (`RicardoMoya/101_SpecLab_template`) y se han completado los TODO.

App desplegada: https://speclab-erickowalski.streamlit.app

## Cómo ejecutarlo

```bash
pip install -r requirements.txt

# indexar el corpus (crea la carpeta chroma_db)
export GOOGLE_API_KEY="tu_clave"
python indexador.py

# lanzar la app
streamlit run app.py
```

La API key no está en el repositorio. Se puede poner en la barra lateral de la app, como variable de entorno `GOOGLE_API_KEY` o en `.streamlit/secrets.toml`.

Si no existe la base documental, en la barra lateral aparece el botón «Indexar corpus».

## Archivos

- `app.py`: interfaz de Streamlit y control de las fases.
- `config.py`: rutas y parámetros.
- `esquemas.py`: modelos Pydantic del PRD y del documento técnico.
- `prompts.py`: prompts de las cadenas.
- `cadenas.py`: cadenas de LangChain (conversación, PRD y documento técnico).
- `indexador.py`: carga los Markdown del corpus y los guarda en ChromaDB.
- `rag.py`: búsqueda en ChromaDB.
- `exportadores.py`: pasa los documentos a Markdown y CSV.
- `ejemplos/`: ejemplos generados con la app.

## Funcionamiento

1. Fase de producto: el asistente hace preguntas sobre la aplicación. Con el botón «Generar PRD» se genera el PRD con `with_structured_output` y Pydantic.
2. Fase técnica: el asistente pregunta por las preferencias técnicas, que se van guardando.
3. Con «Generar documento técnico» se busca en ChromaDB con cada preferencia (k=3), se juntan los documentos sin repetir y se pasan como contexto al modelo. Las fuentes que no vienen del corpus se quitan.

El historial de la conversación se guarda en `st.session_state` y se pasa al modelo con `MessagesPlaceholder`. Si el usuario pide cambios después de generar un documento, se marca como pendiente y al regenerarlo se le pasa la versión anterior (del PRD o del documento técnico) para que solo cambie lo necesario. Si falla la generación se muestra el error y se mantiene el documento anterior.

Cada Markdown del corpus se indexa como un documento completo (sin trocear) con `UnstructuredMarkdownLoader(mode="single")` y embeddings `gemini-embedding-001`, en lotes de 8. En los metadatos se guarda la ruta del archivo para saber de dónde sale cada documento.

## CSV para Jira

El CSV tiene una fila por historia. Se importa en Jira desde System > External system import > CSV (codificación UTF-8, separador coma) y las columnas se mapean así:

| Columna del CSV | Campo de Jira | Contenido |
|---|---|---|
| `Summary` | Summary | `HU-01. Título` |
| `Issue Type` | Issue Type | `Story` |
| `Description` | Description | Enunciado, caso de uso (`CU-01`) y criterios de aceptación |
| `Labels` | Labels | `speclab` |

El identificador de la historia va en el Summary y el del caso de uso en la Description, así que la relación entre los dos se mantiene en Jira.
