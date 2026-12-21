"""Recuperación de documentación técnica desde ChromaDB."""
import chromadb
from langchain_chroma import Chroma
from langchain_google_genai import GoogleGenerativeAIEmbeddings

from config import CHROMA_DB_PATH, COLLECTION_NAME, EMBEDDING_MODEL


def contar_documentos():
    if not CHROMA_DB_PATH.exists():
        return 0
    try:
        cliente = chromadb.PersistentClient(path=str(CHROMA_DB_PATH))
        return cliente.get_collection(COLLECTION_NAME).count()
    except Exception:
        return 0


def recuperar_documentos(consulta: str, api_key: str, k: int):
    embeddings = GoogleGenerativeAIEmbeddings(model=EMBEDDING_MODEL, google_api_key=api_key)
    base = Chroma(collection_name=COLLECTION_NAME, embedding_function=embeddings,
                  persist_directory=str(CHROMA_DB_PATH))
    return base.similarity_search(consulta, k=k)
