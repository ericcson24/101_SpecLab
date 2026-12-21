"""Carga cada Markdown con Unstructured y lo indexa como un documento en ChromaDB."""
import os
import time
from getpass import getpass

os.environ.setdefault("UNSTRUCTURED_DISABLE_NOTICE", "1")
os.environ.setdefault("DO_NOT_TRACK", "true")
os.environ.setdefault("SCARF_NO_ANALYTICS", "true")

import chromadb
from langchain_chroma import Chroma
from langchain_community.document_loaders import UnstructuredMarkdownLoader
from langchain_google_genai import GoogleGenerativeAIEmbeddings

from config import BATCH_SIZE, CHROMA_DB_PATH, COLLECTION_NAME, CORPUS_PATH, EMBEDDING_MODEL


def cargar_corpus():
    """Un documento por Markdown, sin fragmentación, con su procedencia en los metadatos."""
    archivos = sorted(archivo for archivo in CORPUS_PATH.rglob("*")
                      if archivo.is_file() and archivo.suffix.lower() == ".md")
    if not archivos:
        raise ValueError(f"No hay documentos Markdown en {CORPUS_PATH}")

    documentos = []
    for archivo in archivos:
        doc = UnstructuredMarkdownLoader(str(archivo), mode="single").load()[0]
        ruta = archivo.relative_to(CORPUS_PATH).as_posix()
        primera = archivo.read_text(encoding="utf-8").splitlines()[0]
        doc.metadata = {
            "source": ruta,                       # p. ej. 02_backend/flask.md
            "area": archivo.parent.name,           # p. ej. 02_backend
            "title": primera.lstrip("# ").strip(),  # título de la ficha
        }
        documentos.append(doc)
    return documentos


def indexar(api_key: str | None = None, verbose: bool = True) -> int:
    """Carga los Markdown, los indexa y muestra los registros almacenados."""
    # 1. Obtenemos la clave del proveedor.
    if not api_key:
        api_key = os.environ.get("GOOGLE_API_KEY", "").strip()
    if not api_key:
        api_key = getpass("Introduce tu API key de Google (entrada oculta): ").strip()
    if not api_key:
        raise ValueError("La API key no puede estar vacía. No se ha modificado la base.")

    # 2. Cargamos un documento por Markdown, sin fragmentación.
    documentos = cargar_corpus()

    # 3. Configuramos embeddings y comprobamos la clave antes de tocar la base.
    embeddings = GoogleGenerativeAIEmbeddings(model=EMBEDDING_MODEL, google_api_key=api_key)
    embeddings.embed_query("prueba")

    # Previamente borramos la colección en caso de que exista.
    cliente = chromadb.PersistentClient(path=str(CHROMA_DB_PATH))
    if COLLECTION_NAME in [c.name for c in cliente.list_collections()]:
        cliente.delete_collection(COLLECTION_NAME)

    vectorstore = Chroma(collection_name=COLLECTION_NAME, embedding_function=embeddings,
                         persist_directory=str(CHROMA_DB_PATH))
    for inicio in range(0, len(documentos), BATCH_SIZE):
        lote = documentos[inicio:inicio + BATCH_SIZE]
        # La capa gratuita de Gemini limita los tokens de embeddings por minuto:
        # si salta el límite (429) esperamos y reintentamos el mismo lote.
        for intento in range(6):
            try:
                vectorstore.add_documents(lote, ids=[d.metadata["source"] for d in lote])
                break
            except Exception as e:
                if "429" not in str(e) and "RESOURCE_EXHAUSTED" not in str(e) or intento == 5:
                    raise
                if verbose:
                    print("Límite de la API alcanzado, esperando 60 s...")
                time.sleep(60)
        if verbose:
            print(f"Indexados {inicio + len(lote)}/{len(documentos)}")

    # 4. Comprobamos y mostramos lo guardado en ChromaDB.
    guardado = vectorstore.get(include=["metadatas"])
    if verbose:
        print(f"\nColección '{COLLECTION_NAME}': {len(guardado['ids'])} documentos")
        for meta in guardado["metadatas"]:
            print(f"  - {meta['source']}  ({meta['title']})")
    return len(guardado["ids"])


if __name__ == "__main__":
    indexar()
