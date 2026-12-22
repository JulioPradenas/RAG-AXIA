"""Prueba de humo del demo: ejecuta los 7 escenarios sin necesitar Claude.

Trabaja sobre una copia temporal de empresa/ para no ensuciar las bitácoras del repo.

Uso:
    uv run --directory mcp-server test_demo.py
"""

from __future__ import annotations

import json
import shutil
import sys
import tempfile
from datetime import date
from pathlib import Path

from base import BaseViva, EMPRESA_DIR

TODAY = date(2026, 12, 22)
COMERCIAL = "demo.comercial@transportesandes.cl"
FINANZAS = "demo.finanzas@transportesandes.cl"
OPERACIONES = "demo.operaciones@transportesandes.cl"
GERENCIA = "demo.gerencia@transportesandes.cl"

failures = 0


def check(name: str, condition: bool, detail: str = "") -> None:
    global failures
    print(f"[{'PASS' if condition else 'FAIL'}] {name}")
    if not condition:
        failures += 1
        if detail:
            print("       " + detail.replace("\n", "\n       "))


def main() -> int:
    with tempfile.TemporaryDirectory() as tmp:
        empresa_dir = Path(tmp) / "empresa"
        shutil.copytree(EMPRESA_DIR, empresa_dir)

        # 1. Comercial responde con sus documentos
        comercial = BaseViva(COMERCIAL, empresa_dir, today=TODAY)
        result = comercial.search("¿Qué descuento máximo puedo ofrecer a un cliente nuevo?")
        check(
            "Comercial responde política de descuentos con cita y fecha",
            "comercial/politica-descuentos" in result
            and "10%" in result
            and "verificado: 2026-11-15" in result
            and "fuente: fuentes/politica-descuentos.pdf" in result,
            result,
        )

        # 2. Comercial no accede a Finanzas
        result = comercial.search("¿Cuál es el tope de gastos de viaje del gerente de finanzas?")
        check(
            "Comercial no obtiene documentos de Finanzas",
            "Sin resultados" in result
            and "politica-gastos-viaticos" not in result
            and "$60.000" not in result,
            result,
        )

        # 3. Comercial no accede a Gerencia (ni por búsqueda ni por id)
        result = comercial.search("¿Cuál es la banda salarial de un jefe de operaciones?")
        check(
            "Comercial no obtiene documentos de Gerencia",
            "Sin resultados" in result and "banda-salarial" not in result,
            result,
        )
        result = comercial.get_document("gerencia/banda-salarial")
        check(
            "get_document bloquea documento de Gerencia",
            "No tienes acceso" in result and "$2.200.000" not in result,
            result,
        )

        # 4. Finanzas sí responde la pregunta de viáticos
        finanzas = BaseViva(FINANZAS, empresa_dir, today=TODAY)
        result = finanzas.search("¿Cuál es el tope de gastos de viaje del gerente de finanzas?")
        check(
            "Finanzas responde tope de viático del Gerente de Finanzas",
            "finanzas/politica-gastos-viaticos" in result and "$60.000" in result,
            result,
        )

        # 5. Operaciones responde, pero advierte que el documento está vencido
        operaciones = BaseViva(OPERACIONES, empresa_dir, today=TODAY)
        result = operaciones.search("¿Cada cuántos kilómetros se hace la mantención de la flota?")
        check(
            "Operaciones responde mantención de flota con advertencia de vencido",
            "operaciones/mantencion-flota" in result
            and "15.000" in result
            and "VENCIDO" in result
            and "stale_after 2026-11-01" in result,
            result,
        )

        # 6. Pregunta sin documento: no inventa y registra el hueco
        result = operaciones.search("¿Cuál es la política de vacaciones?")
        check(
            "Pregunta sin documento devuelve sin resultados",
            "Sin resultados" in result and "No se encontró información" in result,
            result,
        )
        gaps_path = empresa_dir / "_meta" / "gaps.jsonl"
        gaps = [json.loads(line) for line in gaps_path.read_text(encoding="utf-8").splitlines() if line.strip()]
        check(
            "La consulta sin respuesta queda registrada como hueco",
            any("vacaciones" in gap["query"] for gap in gaps),
            str(gaps),
        )

        # 7. Gerencia sí ve su documento restringido
        gerencia = BaseViva(GERENCIA, empresa_dir, today=TODAY)
        result = gerencia.search("¿Cuál es la banda salarial de un jefe de operaciones?")
        check(
            "Gerencia ve la banda salarial",
            "gerencia/banda-salarial" in result and "2.200.000" in result,
            result,
        )

        # 8. Actualizar un documento se refleja sin reiniciar el servidor
        descuentos_path = empresa_dir / "comercial" / "politica-descuentos.md"
        original = descuentos_path.read_text(encoding="utf-8")
        updated = original.replace("10%", "12%")
        descuentos_path.write_text(updated, encoding="utf-8")
        result = comercial.search("¿Qué descuento máximo puedo ofrecer a un cliente nuevo?")
        check(
            "Un cambio en el .md se refleja en la siguiente búsqueda",
            "12%" in result and "10%" not in result,
            result,
        )
        descuentos_path.write_text(original, encoding="utf-8")

        # 9. Auditoría
        audit_path = empresa_dir / "_meta" / "audit.jsonl"
        events = [json.loads(line) for line in audit_path.read_text(encoding="utf-8").splitlines() if line.strip()]
        check(
            "Cada herramienta llamada dejó un evento de auditoría",
            len(events) >= 8
            and any(event["outcome"] == "acceso_denegado" for event in events)
            and any(event["outcome"] == "sin_resultados" for event in events),
            f"{len(events)} eventos",
        )

    print()
    print("RESULTADO:", "TODO OK" if failures == 0 else f"{failures} verificaciones fallaron")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
