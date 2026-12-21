"""Carga cada Markdown con Unstructured y lo indexa como un documento en ChromaDB."""
import os
import time
from getpass import getpass

from langchain_chroma import Chroma
from langchain_community.document_loaders import UnstructuredMarkdownLoader
from langchain_google_genai import GoogleGenerativeAIEmbeddings

from config import BATCH_SIZE, CHROMA_DB_PATH, COLLECTION_NAME, CORPUS_PATH, EMBEDDING_MODEL


def indexar(api_key=None):
    """Carga los Markdown, los indexa y muestra los registros almacenados."""
    # 1. Obtenemos la clave del proveedor.
    if not api_key:
        api_key = os.environ.get("GOOGLE_API_KEY", "").strip()
    if not api_key:
        api_key = getpass("Introduce tu API key de Google (entrada oculta): ").strip()
    if not api_key:
        raise ValueError("La API key no puede estar vacía. No se ha modificado la base.")

    # 2. Cargamos un documento por Markdown, sin fragmentación.
    archivos = sorted(archivo for archivo in CORPUS_PATH.rglob("*")
                      if archivo.is_file() and archivo.suffix.lower() == ".md")
    if not archivos:
        raise ValueError(f"No hay documentos Markdown en {CORPUS_PATH}")

    documentos = []
    for archivo in archivos:
        loader = UnstructuredMarkdownLoader(str(archivo), mode="single")
        doc = loader.load()[0]
        doc.metadata["source"] = archivo.relative_to(CORPUS_PATH).as_posix()
        doc.metadata["title"] = archivo.stem
        documentos.append(doc)
    print("Documentos cargados:", len(documentos))

    # 3. Configuramos embeddings e indexamos en lotes.
    embeddings = GoogleGenerativeAIEmbeddings(model=EMBEDDING_MODEL, google_api_key=api_key)

    # Indexamos. Previamente borramos la colección en caso de que exista
    base = Chroma(collection_name=COLLECTION_NAME, embedding_function=embeddings,
                  persist_directory=str(CHROMA_DB_PATH))
    base.delete_collection()
    base = Chroma(collection_name=COLLECTION_NAME, embedding_function=embeddings,
                  persist_directory=str(CHROMA_DB_PATH))

    for i in range(0, len(documentos), BATCH_SIZE):
        lote = documentos[i:i + BATCH_SIZE]
        try:
            base.add_documents(lote)
        except Exception as e:
            print("Error al indexar:", e)
            print("Espero 60 segundos y lo vuelvo a intentar...")
            time.sleep(60)
            base.add_documents(lote)
        print("Indexados", i + len(lote), "de", len(documentos))

    # 4. Comprobamos y mostramos lo guardado en ChromaDB.
    datos = base.get()
    print("Documentos en la colección:", len(datos["ids"]))
    for metadatos in datos["metadatas"]:
        print(" -", metadatos["source"])
    return len(datos["ids"])


if __name__ == "__main__":
    indexar()
