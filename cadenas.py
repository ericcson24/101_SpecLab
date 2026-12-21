from langchain_core.messages import BaseMessage
from langchain_google_genai import ChatGoogleGenerativeAI

from esquemas import PRD, DocumentoTecnico
from prompts import (CONVERSACION_PRODUCTO_PROMPT, CONVERSACION_TECNICA_PROMPT,
                     DOCUMENTO_TECNICO_PROMPT, PRD_PROMPT)


def responder_conversacion(mensaje: str, historial: list[BaseMessage], fase: str,
                            llm: ChatGoogleGenerativeAI) -> str:
    """Ejecuta la cadena de conversación adecuada para la fase controlada por Python."""
    prompt = CONVERSACION_PRODUCTO_PROMPT if fase == "producto" else CONVERSACION_TECNICA_PROMPT
    cadena = prompt | llm
    respuesta = cadena.invoke({"historial": historial, "mensaje": mensaje})
    return respuesta.text


def generar_prd(historial: list, llm, prd_anterior="No hay PRD anterior."):
    cadena = PRD_PROMPT | llm.with_structured_output(PRD)
    prd = cadena.invoke({"historial": historial, "prd_anterior": prd_anterior})
    if prd is None:
        raise ValueError("El modelo no ha devuelto un PRD válido")
    return prd


def generar_documento_tecnico(prd_markdown: str, preferencias: str, contexto: str, llm,
                              documento_anterior="No hay documento anterior."):
    cadena = DOCUMENTO_TECNICO_PROMPT | llm.with_structured_output(DocumentoTecnico)
    documento = cadena.invoke({"prd": prd_markdown, "preferencias": preferencias,
                               "contexto": contexto, "documento_anterior": documento_anterior})
    if documento is None:
        raise ValueError("El modelo no ha devuelto un documento técnico válido")
    return documento
