"""Interfaz Streamlit de 101_SpecLab.

Un único asistente y un único hilo por sesión. Python controla la fase
(producto -> técnica) y qué cadena se ejecuta: las cadenas no deciden nada.
"""
import os

import streamlit as st
from langchain_core.exceptions import OutputParserException
from langchain_core.messages import AIMessage, HumanMessage
from langchain_google_genai import ChatGoogleGenerativeAI
from pydantic import ValidationError

from cadenas import (generar_consultas_rag, generar_documento_tecnico, generar_prd,
                     responder_conversacion)
from config import MODELOS, SEARCH_K, TEMPERATURE
from exportadores import documento_tecnico_a_markdown, historias_a_csv, prd_a_markdown
from rag import BaseNoDisponible, base_disponible, recuperar_contexto

st.set_page_config(page_title="101_SpecLab", page_icon="🧭", layout="wide")
st.title("101_SpecLab")
st.caption("Asistente para definir productos de software")


def iniciar_estado() -> None:
    """Inicializa la información que vive solo durante esta sesión de Streamlit."""
    valores = {
        "mensajes": [{
            "rol": "assistant",
            "contenido": "Soy SpecLab, tu asistente para definir productos de software. Cuéntame qué aplicación quieres crear.",
            "fase": "producto"}],
        "fase": "producto",
        "preferencias_tecnicas": [],
        "prd": None,
        "prd_markdown": None,
        "prd_version": 0,
        "documento_tecnico": None,
        "documento_tecnico_markdown": None,
        "documento_tecnico_version": 0,
        "historias_csv": None,
        "fuentes_recuperadas": [],
        "consultas_rag": [],
        "documento_tecnico_pendiente": False,
        "prd_pendiente": False,
        "error": None,
        "mensaje_exito": None}
    for clave, valor in valores.items():
        st.session_state.setdefault(clave, valor)


def historial_langchain() -> list:
    """Convierte los mensajes guardados en mensajes de LangChain (todo el hilo)."""
    historial = []
    for m in st.session_state.mensajes:
        clase = HumanMessage if m["rol"] == "user" else AIMessage
        historial.append(clase(content=m["contenido"]))
    return historial


def decir(texto: str) -> None:
    st.session_state.mensajes.append({"rol": "assistant", "contenido": texto,
                                      "fase": st.session_state.fase})


def error_validacion(documento: str, e: Exception) -> None:
    st.session_state.error = (f"La salida del modelo para el {documento} no es válida y no se ha "
                              f"guardado. Se conserva la última versión válida.\n\nDetalle: {e}")


iniciar_estado()

# ------------------------------------------------------------------ barra lateral
with st.sidebar:
    st.header("Configuración")
    clave_entorno = os.environ.get("GOOGLE_API_KEY", "")
    try:
        clave_entorno = st.secrets.get("GOOGLE_API_KEY", clave_entorno)
    except Exception:
        pass  # no hay secrets.toml
    if clave_entorno:
        # La clave del servidor no se manda al navegador
        api_key = clave_entorno
        st.caption("API key configurada en el servidor")
    else:
        api_key = st.text_input("API key de Google (Gemini)", type="password",
                                help="Se usa solo en esta sesión. No se guarda en el repositorio.")
    modelo = st.selectbox("Modelo", MODELOS)
    temperatura = st.slider("Temperatura", 0.0, 1.0, TEMPERATURE, 0.1)

    st.divider()
    st.subheader("Base documental")
    n_docs = base_disponible()
    if n_docs:
        st.success(f"ChromaDB: {n_docs} documentos indexados")
    else:
        st.warning("No hay base documental. Indexa el corpus antes de generar el documento técnico.")
    # Solo se puede indexar si no hay base, para que nadie borre la colección desde la app desplegada
    if not n_docs and st.button("Indexar corpus", icon=":material/database:", disabled=not api_key.strip()):
        from indexador import indexar
        try:
            with st.spinner("Indexando los Markdown del corpus..."):
                total = indexar(api_key.strip(), verbose=False)
            st.session_state.mensaje_exito = f"Corpus indexado: {total} documentos."
        except Exception as e:
            st.session_state.error = f"No se ha podido indexar el corpus: {e}"
        st.rerun()

    st.divider()
    fases = {"producto": "1 · Definición del producto (PRD)", "tecnica": "2 · Preferencias técnicas"}
    st.subheader("Fase actual")
    st.info(fases[st.session_state.fase])
    if st.session_state.prd_pendiente:
        st.warning("Hay cambios en la conversación que aún no están en el PRD.")
    if st.session_state.documento_tecnico_pendiente:
        st.warning("El documento técnico está pendiente de actualizar.")
    if st.button("Reiniciar sesión", icon=":material/restart_alt:"):
        st.session_state.clear()
        st.rerun()

# Modelo creado una vez leída la configuración.
llm = None
if api_key.strip():
    # Pocos reintentos y timeout para que un fallo del proveedor se vea en la interfaz
    # en lugar de dejar la app esperando.
    llm = ChatGoogleGenerativeAI(model=modelo, google_api_key=api_key.strip(),
                                 temperature=float(temperatura), max_retries=3, timeout=90)

# ------------------------------------------------------------------ acciones
hay_usuario = any(m["rol"] == "user" for m in st.session_state.mensajes)
col1, col2, col3 = st.columns(3)
generar_prd_click = col1.button("Generar PRD", icon=":material/description:",
                                disabled=not hay_usuario, use_container_width=True)
if st.session_state.fase == "producto":
    cambio_fase = col2.button("Pasar a preferencias técnicas", icon=":material/arrow_forward:",
                              disabled=st.session_state.prd is None, use_container_width=True)
else:
    cambio_fase = col2.button("Volver a definir el producto", icon=":material/arrow_back:",
                              use_container_width=True)
generar_doc_click = col3.button("Generar documento técnico", icon=":material/engineering:",
                                disabled=st.session_state.prd is None or st.session_state.fase != "tecnica",
                                use_container_width=True)

if cambio_fase:
    if st.session_state.fase == "producto":
        st.session_state.fase = "tecnica"
        decir("Pasamos al documento técnico. ¿Qué tecnologías, restricciones o preferencias "
              "tienes para el desarrollo (lenguaje, framework, base de datos, despliegue...)?")
    else:
        st.session_state.fase = "producto"
        decir("Volvemos a la definición del producto. Dime qué quieres cambiar del PRD.")
    st.rerun()

if generar_prd_click:
    st.session_state.error = None
    if llm is None:
        st.session_state.error = "Introduce la API key de Google en la barra lateral."
    else:
        try:
            with st.spinner("Generando PRD..."):
                prd = generar_prd(historial_langchain(), llm,
                                  st.session_state.prd_markdown or "No hay PRD anterior.")
            st.session_state.prd = prd
            st.session_state.prd_markdown = prd_a_markdown(prd)
            st.session_state.historias_csv = historias_a_csv(prd)
            st.session_state.prd_version += 1
            st.session_state.prd_pendiente = False
            if st.session_state.documento_tecnico is not None:
                st.session_state.documento_tecnico_pendiente = True
            decir(f"He generado `PRD.md` (versión {st.session_state.prd_version}) con "
                  f"{len(prd.casos_uso)} casos de uso y {len(prd.historias_usuario)} historias. "
                  "Revísalo en la pestaña PRD. Puedes pedirme correcciones o pasar a las "
                  "preferencias técnicas.")
        except (ValidationError, OutputParserException, ValueError) as e:
            error_validacion("PRD", e)
        except Exception as e:
            st.session_state.error = f"Error del proveedor al generar el PRD: {e}"
    st.rerun()

if generar_doc_click:
    st.session_state.error = None
    preferencias = "\n".join(f"- {p}" for p in st.session_state.preferencias_tecnicas) \
        or "El usuario no ha indicado preferencias técnicas."
    if llm is None:
        st.session_state.error = "Introduce la API key de Google en la barra lateral."
    else:
        try:
            # Único punto en el que se consulta el RAG: al generar el documento técnico.
            with st.spinner("Consultando el corpus técnico..."):
                consultas = generar_consultas_rag(preferencias, llm)
                contexto, fuentes = recuperar_contexto(consultas, api_key.strip(), SEARCH_K)
            st.session_state.consultas_rag = consultas
            st.session_state.fuentes_recuperadas = fuentes
            with st.spinner("Generando documento técnico..."):
                documento = generar_documento_tecnico(
                    st.session_state.prd_markdown, preferencias, contexto, llm,
                    [f["fuente"] for f in fuentes],
                    st.session_state.documento_tecnico_markdown or "No hay documento anterior.")
            st.session_state.documento_tecnico = documento
            st.session_state.documento_tecnico_markdown = documento_tecnico_a_markdown(documento)
            st.session_state.documento_tecnico_version += 1
            st.session_state.documento_tecnico_pendiente = False
            decir(f"He consultado el corpus ({len(fuentes)} documentos recuperados) y he generado "
                  f"`docu_tech.md` (versión {st.session_state.documento_tecnico_version}). "
                  "Lo tienes en la pestaña Documento técnico y las fuentes en «Fuentes RAG».")
        except BaseNoDisponible as e:
            st.session_state.error = str(e)
        except (ValidationError, OutputParserException, ValueError) as e:
            error_validacion("documento técnico", e)
        except Exception as e:
            st.session_state.error = f"Error al generar el documento técnico: {e}"
    st.rerun()

# ------------------------------------------------------------------ avisos
if st.session_state.error:
    st.error(st.session_state.error, icon=":material/error:")
if st.session_state.mensaje_exito:
    st.success(st.session_state.mensaje_exito)
    st.session_state.mensaje_exito = None

# ------------------------------------------------------------------ pestañas
tab_chat, tab_prd, tab_tec, tab_fuentes = st.tabs(
    ["Conversación", "PRD", "Documento técnico", "Fuentes RAG"])

with tab_chat:
    for m in st.session_state.mensajes:
        with st.chat_message(m["rol"]):
            st.markdown(m["contenido"])

with tab_prd:
    if st.session_state.prd_markdown:
        c1, c2 = st.columns(2)
        c1.download_button("Descargar PRD.md", st.session_state.prd_markdown, file_name="PRD.md",
                           mime="text/markdown", icon=":material/download:")
        c2.download_button("Descargar historias (CSV Jira)", st.session_state.historias_csv,
                           file_name="historias_usuario.csv", mime="text/csv",
                           icon=":material/table_view:")
        st.caption(f"Versión {st.session_state.prd_version}")
        st.markdown(st.session_state.prd_markdown)
    else:
        st.info("Todavía no se ha generado el PRD.")

with tab_tec:
    if st.session_state.documento_tecnico_markdown:
        st.download_button("Descargar docu_tech.md", st.session_state.documento_tecnico_markdown,
                           file_name="docu_tech.md", mime="text/markdown",
                           icon=":material/download:")
        st.caption(f"Versión {st.session_state.documento_tecnico_version}")
        st.markdown(st.session_state.documento_tecnico_markdown)
    else:
        st.info("Todavía no se ha generado el documento técnico.")

with tab_fuentes:
    if st.session_state.fuentes_recuperadas:
        st.write("Consultas lanzadas contra ChromaDB:")
        for c in st.session_state.consultas_rag:
            st.markdown(f"- `{c}`")
        st.write("Documentos recuperados (procedencia):")
        st.dataframe(st.session_state.fuentes_recuperadas, use_container_width=True)
    else:
        st.info("El corpus solo se consulta al generar el documento técnico.")

# ------------------------------------------------------------------ chat
mensaje = st.chat_input("Escribe tu mensaje")
if mensaje:
    st.session_state.error = None
    if llm is None:
        st.session_state.error = "Introduce la API key de Google en la barra lateral."
        st.rerun()
    historial = historial_langchain()
    st.session_state.mensajes.append({"rol": "user", "contenido": mensaje,
                                      "fase": st.session_state.fase})
    with tab_chat:
        with st.chat_message("user"):
            st.markdown(mensaje)
    try:
        with st.spinner("Pensando..."):
            respuesta = responder_conversacion(
                mensaje, historial, st.session_state.fase, llm,
                st.session_state.prd_markdown or "Todavía no hay PRD.")
        decir(respuesta)
        if st.session_state.fase == "producto" and st.session_state.prd is not None:
            st.session_state.prd_pendiente = True
        if st.session_state.fase == "tecnica":
            st.session_state.preferencias_tecnicas.append(mensaje)
            if st.session_state.documento_tecnico is not None:
                st.session_state.documento_tecnico_pendiente = True
    except Exception as e:
        st.session_state.mensajes.pop()  # el mensaje no se ha procesado
        st.session_state.error = f"Error del proveedor en la conversación: {e}"
    st.rerun()
