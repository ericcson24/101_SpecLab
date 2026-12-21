"""Exportaciones deterministas desde datos validados: no requieren un LLM."""
import csv
import io

from esquemas import PRD, DocumentoTecnico


def _celda(texto: str) -> str:
    return str(texto).replace("|", "/").replace("\n", " ")


def prd_a_markdown(prd: PRD) -> str:
    lineas = ["# PRD", "", "## 1. Introducción", "", prd.introduccion, "",
              "## 2. Objetivos de la aplicación", ""]
    lineas += [f"- {objetivo}" for objetivo in prd.objetivos]
    lineas += ["", "## 3. Casos de uso", "", "| Identificador | Nombre | Actor | Descripción |",
               "|---|---|---|---|"]
    lineas += [f"| {c.identificador} | {_celda(c.nombre)} | {_celda(c.actor)} | {_celda(c.descripcion)} |"
               for c in prd.casos_uso]
    lineas += ["", "## 4. Historias de usuario", ""]
    for h in prd.historias_usuario:
        lineas += [f"### {h.identificador}. {h.titulo}", "",
                   f"**Caso de uso asociado:** {h.caso_uso_asociado}.", "", h.enunciado, "",
                   "**Criterios de aceptación**", ""]
        lineas += [f"- {criterio}" for criterio in h.criterios_aceptacion]
        lineas.append("")
    if prd.aspectos_pendientes:
        lineas += ["## 5. Aspectos pendientes de definir", ""]
        lineas += [f"- {p}" for p in prd.aspectos_pendientes]
        lineas.append("")
    return "\n".join(lineas)


def documento_tecnico_a_markdown(documento: DocumentoTecnico) -> str:
    lineas = ["# Documento técnico", "", "## 1. Contexto y restricciones", "",
              documento.contexto_restricciones, "", "## 2. Tecnologías seleccionadas", ""]
    for t in documento.tecnologias:
        lineas += [f"### {t.nombre}", "", f"**Estado:** {t.estado}.", "",
                   f"**Función:** {t.funcion}", "", f"**Justificación:** {t.justificacion}", ""]
    lineas += ["## 3. Organización e integración de componentes", "",
               documento.organizacion_integracion, "", "## 4. Reglas de desarrollo", ""]
    lineas += [f"- {regla}" for regla in documento.reglas_desarrollo]
    lineas += ["", "## 5. Fuentes y decisiones pendientes", ""]
    if documento.fuentes:
        lineas += [f"- **{f.fuente}:** {f.uso}" for f in documento.fuentes]
    else:
        lineas.append("- No se han utilizado fuentes del corpus.")
    lineas += ["", "**Decisiones pendientes**", ""]
    lineas += [f"- {d}" for d in documento.decisiones_pendientes] or ["- Ninguna."]
    lineas.append("")
    return "\n".join(lineas)


def historias_a_csv(prd: PRD) -> str:
    """CSV para el importador de Jira (Summary, Issue Type, Description, Labels).

    Se añaden dos columnas que Jira permite mapear a campos personalizados o ignorar:
    el identificador de la historia y su caso de uso, para no perder la relación.
    """
    salida = io.StringIO()
    escritor = csv.writer(salida, quoting=csv.QUOTE_MINIMAL)
    escritor.writerow(["Summary", "Issue Type", "Description", "Labels", "Story ID", "Use Case"])
    for h in prd.historias_usuario:
        descripcion = (f"{h.enunciado}\n\nCaso de uso: {h.caso_uso_asociado}\n\n"
                       "Criterios de aceptación:\n" + "\n".join(f"- {c}" for c in h.criterios_aceptacion))
        escritor.writerow([f"{h.identificador}. {h.titulo}", "Story", descripcion, "speclab",
                           h.identificador, h.caso_uso_asociado])
    return salida.getvalue()
