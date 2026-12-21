"""Recuperación de documentación técnica desde ChromaDB."""
import chromadb
from langchain_chroma import Chroma
from langchain_core.documents import Document
from langchain_google_genai import GoogleGenerativeAIEmbeddings

from config import CHROMA_DB_PATH, COLLECTION_NAME, EMBEDDING_MODEL, SEARCH_K


class BaseNoDisponible(Exception):
    """No existe la colección de ChromaDB o está vacía."""


def base_disponible() -> int:
    """Devuelve el número de documentos indexados (0 si no hay base)."""
    if not CHROMA_DB_PATH.exists():
        return 0
    try:
        cliente = chromadb.PersistentClient(path=str(CHROMA_DB_PATH))
        return cliente.get_collection(COLLECTION_NAME).count()
    except Exception:
        return 0


def _vectorstore(api_key: str) -> Chroma:
    if base_disponible() == 0:
        raise BaseNoDisponible("No hay base documental. Ejecuta el indexador (python indexador.py) "
                               "o pulsa «Indexar corpus» en la barra lateral.")
    embeddings = GoogleGenerativeAIEmbeddings(model=EMBEDDING_MODEL, google_api_key=api_key)
    return Chroma(collection_name=COLLECTION_NAME, embedding_function=embeddings,
                  persist_directory=str(CHROMA_DB_PATH))


def recuperar_documentos(consulta: str, api_key: str, k: int = SEARCH_K) -> list[Document]:
    """Busca los k documentos más parecidos a la consulta."""
    return _vectorstore(api_key).similarity_search(consulta, k=k)


def recuperar_contexto(consultas: list[str], api_key: str, k: int = SEARCH_K):
    """Lanza varias consultas y junta los documentos sin repetir fuentes.

    Devuelve el texto de contexto para el prompt y la lista de fuentes
    (ruta, consulta que lo recuperó) para mostrarla en la interfaz.
    """
    vectorstore = _vectorstore(api_key)
    vistos = {}
    for consulta in consultas:
        for doc in vectorstore.similarity_search(consulta, k=k):
            fuente = doc.metadata.get("source", "desconocida")
            if fuente not in vistos:
                vistos[fuente] = (doc, consulta)

    bloques = []
    fuentes = []
    for fuente, (doc, consulta) in vistos.items():
        bloques.append(f"Fuente: {fuente}\n{doc.page_content}")
        fuentes.append({"fuente": fuente, "titulo": doc.metadata.get("title", ""),
                        "consulta": consulta})
    contexto = "\n\n---\n\n".join(bloques) if bloques else "No se ha recuperado documentación."
    return contexto, fuentes
