"""Estructuras de los dos documentos que genera SpecLab.

Las clases internas describen sus elementos. Los campos son obligatorios;
Pydantic comprueba los tipos y algunas reglas sencillas (identificadores,
relación historia -> caso de uso, estados permitidos), pero no la corrección
del contenido generado.
"""
import re
from typing import Literal

from pydantic import BaseModel, Field, field_validator, model_validator


class PRD(BaseModel):
    """Documento de requisitos del producto."""

    class CasoUso(BaseModel):
        identificador: str = Field(description="Identificador con formato CU-01, CU-02...")
        nombre: str = Field(description="Nombre corto del caso de uso")
        actor: str = Field(description="Actor principal")
        descripcion: str = Field(description="Descripción breve en una o dos frases")

        @field_validator("identificador")
        @classmethod
        def formato_cu(cls, valor: str) -> str:
            valor = valor.strip()
            if not re.fullmatch(r"CU-\d{2}", valor):
                raise ValueError(f"El caso de uso '{valor}' no sigue el formato CU-01")
            return valor

    class HistoriaUsuario(BaseModel):
        identificador: str = Field(description="Identificador con formato HU-01, HU-02...")
        titulo: str = Field(description="Título corto de la historia")
        caso_uso_asociado: str = Field(description="Identificador del caso de uso (CU-xx)")
        enunciado: str = Field(description="Como [tipo de usuario], quiero [acción], para [beneficio]")
        criterios_aceptacion: list[str] = Field(description="Criterios de aceptación verificables")

        @field_validator("identificador")
        @classmethod
        def formato_hu(cls, valor: str) -> str:
            valor = valor.strip()
            if not re.fullmatch(r"HU-\d{2}", valor):
                raise ValueError(f"La historia '{valor}' no sigue el formato HU-01")
            return valor

        @field_validator("enunciado")
        @classmethod
        def formula_historia(cls, valor: str) -> str:
            texto = valor.lower()
            if not (texto.startswith("como") and "quiero" in texto and "para" in texto):
                raise ValueError("El enunciado no sigue la fórmula «Como ..., quiero ..., para ...»")
            return valor.strip()

        @field_validator("criterios_aceptacion")
        @classmethod
        def con_criterios(cls, valor: list[str]) -> list[str]:
            if not valor:
                raise ValueError("Cada historia necesita al menos un criterio de aceptación")
            return valor

    introduccion: str = Field(description="Descripción breve de la aplicación, finalidad y destinatarios")
    objetivos: list[str] = Field(description="Resultados que se pretende conseguir")
    casos_uso: list[CasoUso] = Field(description="Tabla breve de casos de uso")
    historias_usuario: list[HistoriaUsuario] = Field(description="Historias de usuario con criterios")
    aspectos_pendientes: list[str] = Field(
        default_factory=list,
        description="Aspectos que siguen sin definir (no presentarlos como decisiones)")

    @model_validator(mode="after")
    def relaciones(self):
        """Las historias deben apuntar a casos de uso que existan y no repetir identificadores."""
        if not self.casos_uso or not self.historias_usuario:
            raise ValueError("El PRD necesita al menos un caso de uso y una historia de usuario")
        ids_cu = [c.identificador for c in self.casos_uso]
        ids_hu = [h.identificador for h in self.historias_usuario]
        if len(set(ids_cu)) != len(ids_cu) or len(set(ids_hu)) != len(ids_hu):
            raise ValueError("Hay identificadores repetidos en casos de uso o historias")
        for historia in self.historias_usuario:
            if historia.caso_uso_asociado.strip() not in ids_cu:
                raise ValueError(f"{historia.identificador} apunta a {historia.caso_uso_asociado}, "
                                 "que no existe en la tabla de casos de uso")
        return self


class DocumentoTecnico(BaseModel):
    """Tecnologías y criterios de desarrollo propuestos para el producto."""

    class TecnologiaSeleccionada(BaseModel):
        nombre: str = Field(description="Nombre de la tecnología")
        funcion: str = Field(description="Función que cumpliría en el producto")
        justificacion: str = Field(description="Por qué se propone")
        estado: Literal["confirmada", "propuesta", "pendiente"] = Field(
            description="confirmada si la decidió el usuario, propuesta si la sugiere el asistente, "
                        "pendiente si falta decidir")

        @field_validator("estado", mode="before")
        @classmethod
        def normalizar_estado(cls, valor):
            return str(valor).strip().lower()

    class FuenteTecnica(BaseModel):
        fuente: str = Field(description="Ruta del documento del corpus utilizado")
        uso: str = Field(description="Para qué se ha utilizado")

    contexto_restricciones: str = Field(description="Contexto del producto y restricciones")
    tecnologias: list[TecnologiaSeleccionada]
    organizacion_integracion: str = Field(description="Cómo se organizan e integran los componentes")
    reglas_desarrollo: list[str] = Field(description="Reglas o recomendaciones de desarrollo")
    fuentes: list[FuenteTecnica] = Field(description="Documentos del corpus realmente utilizados")
    decisiones_pendientes: list[str] = Field(description="Cuestiones sin decidir o sin información")

    @model_validator(mode="after")
    def minimo(self):
        if not self.tecnologias:
            raise ValueError("El documento técnico necesita al menos una tecnología")
        return self
