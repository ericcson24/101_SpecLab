"""Estructuras de los dos documentos que genera SpecLab.

Las clases internas describen sus elementos. Los campos son obligatorios;
Pydantic comprueba los tipos, pero no la corrección del contenido generado.
"""
from typing import Literal

from pydantic import BaseModel, Field


class PRD(BaseModel):
    """Documento de requisitos del producto."""

    class CasoUso(BaseModel):
        identificador: str = Field(description="Identificador del caso de uso: CU-01, CU-02...")
        nombre: str
        actor: str
        descripcion: str

    class HistoriaUsuario(BaseModel):
        identificador: str = Field(description="Identificador de la historia: HU-01, HU-02...")
        titulo: str
        caso_uso_asociado: str = Field(description="Identificador del caso de uso, por ejemplo CU-01")
        enunciado: str = Field(description="Como ..., quiero ..., para ...")
        criterios_aceptacion: list[str]

    introduccion: str
    objetivos: list[str]
    casos_uso: list[CasoUso]
    historias_usuario: list[HistoriaUsuario]


class DocumentoTecnico(BaseModel):
    """Tecnologías y criterios de desarrollo propuestos para el producto."""

    class TecnologiaSeleccionada(BaseModel):
        nombre: str
        funcion: str
        justificacion: str
        estado: Literal["confirmada", "propuesta", "pendiente"]

    class FuenteTecnica(BaseModel):
        fuente: str = Field(description="Ruta del documento del corpus, por ejemplo 02_backend/flask.md")
        uso: str

    contexto_restricciones: str
    tecnologias: list[TecnologiaSeleccionada]
    organizacion_integracion: str
    reglas_desarrollo: list[str]
    fuentes: list[FuenteTecnica]
    decisiones_pendientes: list[str]
