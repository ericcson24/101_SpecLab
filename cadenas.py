"""Cadenas de LangChain del asistente. Python decide cuál se ejecuta en cada momento."""
from langchain_core.messages import BaseMessage
from langchain_core.output_parsers import StrOutputParser
from langchain_google_genai import ChatGoogleGenerativeAI

from esquemas import PRD, DocumentoTecnico
from prompts import (CONSULTAS_RAG_PROMPT, CONVERSACION_PRODUCTO_PROMPT,
                     CONVERSACION_TECNICA_PROMPT, DOCUMENTO_TECNICO_PROMPT, PRD_PROMPT)


def responder_conversacion(mensaje: str, historial: list[BaseMessage], fase: str,
                           llm: ChatGoogleGenerativeAI, estado_prd: str = "Todavía no hay PRD.") -> str:
    """Ejecuta la cadena de conversación adecuada para la fase controlada por Python."""
    prompt = CONVERSACION_PRODUCTO_PROMPT if fase == "producto" else CONVERSACION_TECNICA_PROMPT
    cadena = prompt | llm | StrOutputParser()
    return cadena.invoke({"historial": historial, "mensaje": mensaje, "estado_prd": estado_prd})


def generar_prd(historial: list[BaseMessage], llm, prd_anterior: str = "No hay PRD anterior.") -> PRD:
    """Salida estructurada: el modelo rellena el esquema y Pydantic lo valida.

    Si la salida no cumple el esquema se lanza una excepción; la app la captura
    y conserva la última versión válida.
    """
    cadena = PRD_PROMPT | llm.with_structured_output(PRD)
    resultado = cadena.invoke({"historial": historial, "prd_anterior": prd_anterior})
    if resultado is None:
        raise ValueError("El modelo no ha devuelto un PRD con la estructura esperada.")
    # Volvemos a validar por si el proveedor devuelve un dict o un objeto sin validar.
    return PRD.model_validate(resultado.model_dump() if isinstance(resultado, PRD) else resultado)


def generar_consultas_rag(preferencias: str, llm) -> list[str]:
    """Convierte las preferencias técnicas en consultas cortas para el corpus."""
    texto = (CONSULTAS_RAG_PROMPT | llm | StrOutputParser()).invoke({"preferencias": preferencias})
    consultas = [linea.strip(" -*•\t") for linea in texto.splitlines() if linea.strip()]
    return consultas[:5] or [preferencias]


def generar_documento_tecnico(prd_markdown: str, preferencias: str, contexto: str, llm,
                              fuentes_validas: list[str],
                              documento_anterior: str = "No hay documento anterior.") -> DocumentoTecnico:
    """Genera el documento técnico con el contexto recuperado del corpus."""
    cadena = DOCUMENTO_TECNICO_PROMPT | llm.with_structured_output(DocumentoTecnico)
    resultado = cadena.invoke({"prd": prd_markdown, "preferencias": preferencias,
                               "contexto": contexto, "documento_anterior": documento_anterior})
    if resultado is None:
        raise ValueError("El modelo no ha devuelto un documento técnico con la estructura esperada.")
    documento = DocumentoTecnico.model_validate(
        resultado.model_dump() if isinstance(resultado, DocumentoTecnico) else resultado)

    # Solo se aceptan como fuentes los documentos que de verdad se recuperaron.
    inventadas = [f.fuente for f in documento.fuentes if f.fuente not in fuentes_validas]
    documento.fuentes = [f for f in documento.fuentes if f.fuente in fuentes_validas]
    if inventadas:
        documento.decisiones_pendientes.append(
            "Se han descartado fuentes que no proceden del corpus recuperado: " + ", ".join(inventadas))
    if not documento.fuentes:
        documento.decisiones_pendientes.append(
            "El corpus no aporta información suficiente para justificar las tecnologías propuestas.")
    return documento
