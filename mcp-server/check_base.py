"""Valida la capa curada de la Base Viva y reporta documentos vencidos.

Uso:
    uv run --directory mcp-server check_base.py
"""

from __future__ import annotations

import json
import sys
from collections import Counter
from datetime import date
from pathlib import Path

from base import EMPRESA_DIR, REPO_DIR, parse_document, stale_check

REQUIRED_FIELDS = [
    "type", "title", "description", "department", "owner",
    "sources", "verified", "stale_after", "allowed_groups", "status",
]


def _is_iso_date(value: str) -> bool:
    try:
        date.fromisoformat(value[:10])
        return True
    except ValueError:
        return False


def _count_jsonl(path: Path) -> int:
    if not path.exists():
        return 0
    return sum(1 for line in path.read_text(encoding="utf-8").splitlines() if line.strip())


def main() -> int:
    today = date.today()
    rows: list[tuple[str, str, str]] = []
    errors = 0
    stale_count = 0
    departments: Counter[str] = Counter()

    for path in sorted(EMPRESA_DIR.rglob("*.md")):
        rel = path.relative_to(EMPRESA_DIR)
        if "_meta" in rel.parts or path.name == "index.md":
            continue
        doc_id = rel.with_suffix("").as_posix()
        doc = parse_document(path, EMPRESA_DIR)
        if doc is None:
            errors += 1
            rows.append(("ERROR", doc_id, "sin frontmatter válido"))
            continue

        problems: list[str] = []
        for field in REQUIRED_FIELDS:
            if field not in doc.meta:
                problems.append(f"falta campo '{field}'")

        expected_department = rel.parts[0] if len(rel.parts) > 1 else ""
        if doc.department != expected_department:
            problems.append(f"department '{doc.department}' no coincide con carpeta '{expected_department}'")
        if not doc.allowed_groups:
            problems.append("allowed_groups vacío")
        if doc.owner == "sin dueño" or "@" not in doc.owner:
            problems.append(f"owner inválido: {doc.owner!r}")
        if doc.verified and not _is_iso_date(doc.verified):
            problems.append(f"verified no es fecha ISO: {doc.verified!r}")
        if doc.stale_after and not _is_iso_date(doc.stale_after):
            problems.append(f"stale_after no es fecha ISO: {doc.stale_after!r}")
        for source in doc.sources:
            if not (REPO_DIR / source).exists():
                problems.append(f"fuente no existe: {source}")
        if doc.status not in {"vigente", "retirado"}:
            problems.append(f"status inválido: {doc.status!r}")

        departments[doc.department] += 1
        stale, stale_msg = stale_check(doc, today)
        if problems:
            errors += len(problems)
            rows.append(("ERROR", doc_id, "; ".join(problems)))
        elif stale:
            stale_count += 1
            rows.append(("VENCIDO", doc_id, f"{doc.title} · {stale_msg}"))
        else:
            rows.append(("OK", doc_id, f"{doc.title} · {stale_msg}"))

    meta_dir = EMPRESA_DIR / "_meta"
    audit_count = _count_jsonl(meta_dir / "audit.jsonl")
    gaps_count = _count_jsonl(meta_dir / "gaps.jsonl")

    print(f"Base Viva · check_base.py · {today.isoformat()}")
    print()
    print(f"Documentos: {len(rows)}  ({', '.join(f'{k}: {v}' for k, v in sorted(departments.items()))})")
    print(f"Errores: {errors} · Vencidos: {stale_count}")
    print()
    for status, doc_id, detail in rows:
        print(f"[{status:<7}] {doc_id:<42} {detail}")
    print()
    print(f"Bitácoras: audit.jsonl {audit_count} eventos · gaps.jsonl {gaps_count} huecos")

    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
