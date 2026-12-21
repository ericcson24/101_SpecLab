import os

import streamlit as st
from langchain_core.messages import AIMessage, HumanMessage
from langchain_google_genai import ChatGoogleGenerativeAI

from cadenas import generar_documento_tecnico, generar_prd, responder_conversacion
from config import MODELOS, SEARCH_K, TEMPERATURE
from exportadores import documento_tecnico_a_markdown, historias_a_csv, prd_a_markdown
from rag import contar_documentos, recuperar_documentos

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
        "documento_tecnico": None,
        "documento_tecnico_markdown": None,
        "historias_csv": None,
        "fuentes_recuperadas": [],
        "documento_tecnico_pendiente": False,
        "prd_pendiente": False,
        "error": None,
        "mensaje_exito": None}
    for clave, valor in valores.items():
        st.session_state.setdefault(clave, valor)


def obtener_historial():
    historial = []
    for m in st.session_state.mensajes:
        if m["rol"] == "user":
            historial.append(HumanMessage(content=m["contenido"]))
        else:
            historial.append(AIMessage(content=m["contenido"]))
    return historial


def mensaje_asistente(texto):
    st.session_state.mensajes.append({"rol": "assistant", "contenido": texto,
                                      "fase": st.session_state.fase})


iniciar_estado()

# ---------------- BARRA LATERAL ----------------
with st.sidebar:
    st.header("Configuración")

    api_key = os.environ.get("GOOGLE_API_KEY", "")
    try:
        api_key = st.secrets["GOOGLE_API_KEY"]
    except Exception:
        pass

    if api_key == "":
        api_key = st.text_input("API key de Google (Gemini)", type="password")
    else:
        st.write("Se está usando la API key del servidor")

    modelo = st.selectbox("Modelo", MODELOS)

    st.divider()
    st.subheader("Base documental")
    num_documentos = contar_documentos()
    if num_documentos > 0:
        st.success(f"Hay {num_documentos} documentos indexados")
    else:
        st.warning("No hay base documental. Hay que indexar el corpus.")
        if st.button("Indexar corpus"):
            if api_key.strip() == "":
                st.session_state.error = "Introduce la API key para poder indexar"
            else:
                from indexador import indexar
                try:
                    with st.spinner("Indexando el corpus, puede tardar un poco..."):
                        total = indexar(api_key.strip())
                    st.session_state.mensaje_exito = f"Corpus indexado: {total} documentos"
                except Exception as e:
                    st.session_state.error = "Error al indexar el corpus: " + str(e)
            st.rerun()

    st.divider()
    if st.session_state.fase == "producto":
        st.info("Fase actual: 1. Definición del producto (PRD)")
    else:
        st.info("Fase actual: 2. Preferencias técnicas")

    if st.session_state.prd_pendiente:
        st.warning("Hay cambios en la conversación que todavía no están en el PRD")
    if st.session_state.documento_tecnico_pendiente:
        st.warning("El documento técnico está pendiente de actualizar")

    if st.button("Reiniciar sesión"):
        st.session_state.clear()
        st.rerun()

# Modelo creado una vez leída la configuración.
llm = None
if api_key.strip():
    llm = ChatGoogleGenerativeAI(model=modelo, google_api_key=api_key.strip(),
                                 temperature=TEMPERATURE, max_retries=2)

# ---------------- BOTONES ----------------
hay_mensajes_usuario = False
for m in st.session_state.mensajes:
    if m["rol"] == "user":
        hay_mensajes_usuario = True

col1, col2, col3 = st.columns(3)
boton_prd = col1.button("Generar PRD", disabled=not hay_mensajes_usuario)
if st.session_state.fase == "producto":
    boton_fase = col2.button("Pasar a preferencias técnicas",
                             disabled=st.session_state.prd is None)
else:
    boton_fase = col2.button("Volver a definir el producto")
boton_doc = col3.button("Generar documento técnico",
                        disabled=st.session_state.prd is None or st.session_state.fase != "tecnica")

if boton_fase:
    if st.session_state.fase == "producto":
        st.session_state.fase = "tecnica"
        mensaje_asistente("Pasamos al documento técnico. ¿Qué tecnologías, restricciones o "
                          "preferencias tienes para el desarrollo?")
    else:
        st.session_state.fase = "producto"
        mensaje_asistente("Volvemos a la definición del producto. ¿Qué quieres cambiar del PRD?")
    st.rerun()

if boton_prd:
    st.session_state.error = None
    if llm is None:
        st.session_state.error = "Introduce la API key de Google en la barra lateral"
    else:
        try:
            prd_anterior = st.session_state.prd_markdown
            if prd_anterior is None:
                prd_anterior = "No hay PRD anterior."
            with st.spinner("Generando PRD..."):
                prd = generar_prd(obtener_historial(), llm, prd_anterior)
            st.session_state.prd = prd
            st.session_state.prd_markdown = prd_a_markdown(prd)
            st.session_state.historias_csv = historias_a_csv(prd)
            st.session_state.prd_pendiente = False
            if st.session_state.documento_tecnico is not None:
                st.session_state.documento_tecnico_pendiente = True
            mensaje_asistente(f"He generado el PRD con {len(prd.casos_uso)} casos de uso y "
                              f"{len(prd.historias_usuario)} historias de usuario. Lo puedes ver "
                              "en la pestaña PRD.")
        except Exception as e:
            st.session_state.error = "No se ha podido generar el PRD: " + str(e)
    st.rerun()

if boton_doc:
    st.session_state.error = None
    if llm is None:
        st.session_state.error = "Introduce la API key de Google en la barra lateral"
    elif contar_documentos() == 0:
        st.session_state.error = "No hay base documental. Pulsa «Indexar corpus» en la barra lateral."
    else:
        try:
            preferencias = "\n".join(st.session_state.preferencias_tecnicas)
            if preferencias == "":
                preferencias = "El usuario no ha indicado preferencias técnicas."

            consultas = list(st.session_state.preferencias_tecnicas)
            if len(consultas) == 0:
                consultas = [st.session_state.prd.introduccion]

            fuentes = []
            rutas = []
            contexto = ""
            with st.spinner("Buscando en el corpus..."):
                for consulta in consultas:
                    documentos = recuperar_documentos(consulta, api_key.strip(), SEARCH_K)
                    for doc in documentos:
                        ruta = doc.metadata["source"]
                        if ruta not in rutas:
                            rutas.append(ruta)
                            fuentes.append({"fuente": ruta, "consulta": consulta})
                            contexto += "Fuente: " + ruta + "\n" + doc.page_content + "\n\n---\n\n"
            if contexto == "":
                contexto = "No se ha recuperado documentación."

            documento_anterior = st.session_state.documento_tecnico_markdown
            if documento_anterior is None:
                documento_anterior = "No hay documento anterior."
            with st.spinner("Generando documento técnico..."):
                documento = generar_documento_tecnico(st.session_state.prd_markdown,
                                                      preferencias, contexto, llm,
                                                      documento_anterior)

            fuentes_correctas = []
            for f in documento.fuentes:
                if f.fuente in rutas:
                    fuentes_correctas.append(f)
            documento.fuentes = fuentes_correctas
            if len(fuentes_correctas) == 0:
                documento.decisiones_pendientes.append(
                    "El corpus no aporta información suficiente para justificar las tecnologías.")

            st.session_state.documento_tecnico = documento
            st.session_state.documento_tecnico_markdown = documento_tecnico_a_markdown(documento)
            st.session_state.fuentes_recuperadas = fuentes
            st.session_state.documento_tecnico_pendiente = False
            mensaje_asistente(f"He consultado el corpus ({len(fuentes)} documentos) y he generado "
                              "el documento técnico. Lo tienes en la pestaña Documento técnico.")
        except Exception as e:
            st.session_state.error = "No se ha podido generar el documento técnico: " + str(e)
    st.rerun()

# ---------------- AVISOS ----------------
if st.session_state.error:
    st.error(st.session_state.error)
if st.session_state.mensaje_exito:
    st.success(st.session_state.mensaje_exito)
    st.session_state.mensaje_exito = None

# ---------------- PESTAÑAS ----------------
tab_chat, tab_prd, tab_tec, tab_fuentes = st.tabs(
    ["Conversación", "PRD", "Documento técnico", "Fuentes RAG"])

with tab_chat:
    for m in st.session_state.mensajes:
        with st.chat_message(m["rol"]):
            st.markdown(m["contenido"])

with tab_prd:
    if st.session_state.prd_markdown is None:
        st.info("Todavía no se ha generado el PRD.")
    else:
        st.download_button("Descargar PRD.md", st.session_state.prd_markdown,
                           file_name="PRD.md", mime="text/markdown",
                           icon=":material/download:")
        st.download_button("Descargar historias para Jira (CSV)", st.session_state.historias_csv,
                           file_name="historias_usuario.csv", mime="text/csv",
                           icon=":material/download:")
        st.markdown(st.session_state.prd_markdown)

with tab_tec:
    if st.session_state.documento_tecnico_markdown is None:
        st.info("Todavía no se ha generado el documento técnico.")
    else:
        st.download_button("Descargar docu_tech.md", st.session_state.documento_tecnico_markdown,
                           file_name="docu_tech.md", mime="text/markdown",
                           icon=":material/download:")
        st.markdown(st.session_state.documento_tecnico_markdown)

with tab_fuentes:
    if len(st.session_state.fuentes_recuperadas) == 0:
        st.info("El corpus solo se consulta al generar el documento técnico.")
    else:
        st.write("Documentos recuperados del corpus:")
        st.table(st.session_state.fuentes_recuperadas)

# ---------------- CHAT ----------------
mensaje = st.chat_input("Escribe tu mensaje")
if mensaje:
    st.session_state.error = None
    if llm is None:
        st.session_state.error = "Introduce la API key de Google en la barra lateral"
        st.rerun()

    historial = obtener_historial()
    st.session_state.mensajes.append({"rol": "user", "contenido": mensaje,
                                      "fase": st.session_state.fase})
    with tab_chat:
        with st.chat_message("user"):
            st.markdown(mensaje)

    try:
        with st.spinner("Pensando..."):
            respuesta = responder_conversacion(mensaje, historial, st.session_state.fase, llm)
        mensaje_asistente(respuesta)

        if st.session_state.fase == "producto" and st.session_state.prd is not None:
            st.session_state.prd_pendiente = True
        if st.session_state.fase == "tecnica":
            st.session_state.preferencias_tecnicas.append(mensaje)
            if st.session_state.documento_tecnico is not None:
                st.session_state.documento_tecnico_pendiente = True
    except Exception as e:
        st.session_state.mensajes.pop()
        st.session_state.error = "Error al responder: " + str(e)
    st.rerun()
