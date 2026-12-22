"""Servidor MCP de la Base Viva (demo con datos sintéticos).

Transporte: stdio (lo lanzan Claude Desktop, OpenCode o cualquier cliente MCP).
Identidad de demostración: variable de entorno DEMO_USER.
"""

from __future__ import annotations

import os
import sys

from mcp.server.mcpserver import MCPServer

from base import BaseViva

DEMO_USER = os.environ.get("DEMO_USER", "demo.comercial@transportesandes.cl")

INSTRUCTIONS = """
Eres el conector de la "Base Viva" de Transportes Andes SpA (empresa ficticia de demostración).

Reglas de uso:
1. Antes de responder cualquier pregunta sobre la empresa (políticas, procedimientos, montos, plazos), usa `search_knowledge`.
2. Responde SOLO con información obtenida de los resultados. No completes con conocimiento general ni inventes cifras.
3. Cita siempre la fuente: título del documento, id y fecha de verificación
   (por ejemplo: "Según Política de descuentos comerciales, comercial/politica-descuentos, verificado 15-11-2026").
4. Si un resultado marca VENCIDO, dilo explícitamente: "Ojo: este documento está vencido (fecha) y debe confirmarse con su dueño".
5. Si la búsqueda no devuelve resultados, di que no encontraste información en los documentos a los que el usuario tiene acceso
   y no des una respuesta alternativa. No supongas contenido de áreas a las que no hay acceso.
6. Nunca reveles ni resumas documentos de áreas a las que el usuario no pertenece. Si te preguntan por información de otra área,
   indica que no tienes acceso con las credenciales actuales.
7. Si necesitas el detalle completo de un resultado, usa `get_document` con su id. Puedes buscar más de una vez si hace falta.
8. Si los resultados existen pero no responden la pregunta, usa `report_gap` para registrar el hueco y dilo al usuario.
9. Puedes usar `whoami` para saber quién consulta y `list_documents` para ver qué documentos tiene disponibles.
"""

mcp = MCPServer("base-viva", instructions=INSTRUCTIONS)


def _base() -> BaseViva:
    return BaseViva(DEMO_USER)


@mcp.tool()
def search_knowledge(query: str, department: str | None = None, limit: int = 3) -> str:
    """Busca en la base de conocimiento de la empresa los documentos a los que el usuario tiene acceso.

    Devuelve los resultados con id, área, dueño, fecha de verificación, estado de vigencia, fuente y extracto.
    Si un documento está vencido (stale_after), lo indica con una advertencia.
    Si no hay resultados, registra la consulta como hueco.

    Args:
        query: Pregunta o tema a buscar, en lenguaje natural.
        department: Opcional. Limita la búsqueda a un área (comercial, operaciones, finanzas, gerencia).
        limit: Número máximo de resultados (1 a 10, por defecto 3).
    """
    return _base().search(query, department=department, limit=limit)


@mcp.tool()
def get_document(doc_id: str) -> str:
    """Devuelve el contenido completo de un documento de la base, si el usuario tiene permiso para verlo.

    Args:
        doc_id: Identificador del documento, por ejemplo "comercial/politica-descuentos".
    """
    return _base().get_document(doc_id)


@mcp.tool()
def list_documents(department: str | None = None) -> str:
    """Lista los documentos que el usuario actual puede ver, con su estado de vigencia.

    Args:
        department: Opcional. Filtra por área (comercial, operaciones, finanzas, gerencia).
    """
    return _base().list_documents(department=department)


@mcp.tool()
def whoami() -> str:
    """Muestra el usuario actual, su cargo y los grupos a los que pertenece."""
    return _base().whoami()


@mcp.tool()
def report_gap(query: str, motivo: str = "") -> str:
    """Registra una pregunta que la base no pudo responder, para que el área correspondiente agregue el documento.

    Args:
        query: La pregunta o tema que no se pudo responder.
        motivo: Breve explicación de por qué no se respondió.
    """
    return _base().report_gap(query, motivo=motivo)


def main() -> None:
    probe = BaseViva(DEMO_USER)
    if not probe.known_user:
        print(
            f"[base-viva] ADVERTENCIA: DEMO_USER={DEMO_USER!r} no existe en empresa/_meta/grupos.yaml. "
            "El usuario no tendrá acceso a ningún documento.",
            file=sys.stderr,
        )
    mcp.run()


if __name__ == "__main__":
    main()
