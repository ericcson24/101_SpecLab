"""Exportaciones deterministas desde datos validados: no requieren un LLM."""
import csv
import io


def prd_a_markdown(prd) -> str:
    texto = "# PRD\n\n"
    texto += "## 1. Introducción\n\n" + prd.introduccion + "\n\n"

    texto += "## 2. Objetivos de la aplicación\n\n"
    for objetivo in prd.objetivos:
        texto += "- " + objetivo + "\n"

    texto += "\n## 3. Casos de uso\n\n"
    texto += "| Identificador | Nombre | Actor | Descripción |\n"
    texto += "|---|---|---|---|\n"
    for caso in prd.casos_uso:
        descripcion = caso.descripcion.replace("|", "/")
        texto += f"| {caso.identificador} | {caso.nombre} | {caso.actor} | {descripcion} |\n"

    texto += "\n## 4. Historias de usuario\n\n"
    for historia in prd.historias_usuario:
        texto += f"### {historia.identificador}. {historia.titulo}\n\n"
        texto += f"**Caso de uso asociado:** {historia.caso_uso_asociado}\n\n"
        texto += historia.enunciado + "\n\n"
        texto += "**Criterios de aceptación**\n\n"
        for criterio in historia.criterios_aceptacion:
            texto += "- " + criterio + "\n"
        texto += "\n"
    return texto


def documento_tecnico_a_markdown(documento) -> str:
    texto = "# Documento técnico\n\n"
    texto += "## 1. Contexto y restricciones\n\n" + documento.contexto_restricciones + "\n\n"

    texto += "## 2. Tecnologías seleccionadas\n\n"
    for tecnologia in documento.tecnologias:
        texto += f"### {tecnologia.nombre}\n\n"
        texto += f"**Estado:** {tecnologia.estado}\n\n"
        texto += f"**Función:** {tecnologia.funcion}\n\n"
        texto += f"**Justificación:** {tecnologia.justificacion}\n\n"

    texto += "## 3. Organización e integración de componentes\n\n"
    texto += documento.organizacion_integracion + "\n\n"

    texto += "## 4. Reglas de desarrollo\n\n"
    for regla in documento.reglas_desarrollo:
        texto += "- " + regla + "\n"

    texto += "\n## 5. Fuentes y decisiones pendientes\n\n"
    if len(documento.fuentes) == 0:
        texto += "- No se han usado fuentes del corpus.\n"
    for fuente in documento.fuentes:
        texto += f"- **{fuente.fuente}:** {fuente.uso}\n"

    texto += "\n**Decisiones pendientes**\n\n"
    if len(documento.decisiones_pendientes) == 0:
        texto += "- Ninguna.\n"
    for decision in documento.decisiones_pendientes:
        texto += "- " + decision + "\n"
    return texto


def historias_a_csv(prd) -> str:
    salida = io.StringIO()
    escritor = csv.writer(salida)
    escritor.writerow(["Summary", "Issue Type", "Description", "Labels"])
    for historia in prd.historias_usuario:
        descripcion = historia.enunciado + "\n\n"
        descripcion += "Caso de uso: " + historia.caso_uso_asociado + "\n\n"
        descripcion += "Criterios de aceptación:\n"
        for criterio in historia.criterios_aceptacion:
            descripcion += "- " + criterio + "\n"
        resumen = historia.identificador + ". " + historia.titulo
        escritor.writerow([resumen, "Story", descripcion, "speclab"])
    return salida.getvalue()
