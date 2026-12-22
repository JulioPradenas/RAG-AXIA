"""Núcleo de la Base Viva: carga de documentos, permisos, búsqueda y bitácoras."""

from __future__ import annotations

import json
import math
import re
import unicodedata
from collections import Counter
from dataclasses import dataclass
from datetime import date, datetime, timezone
from pathlib import Path
from typing import Any

import yaml

REPO_DIR = Path(__file__).resolve().parent.parent
EMPRESA_DIR = REPO_DIR / "empresa"
META_DIR = EMPRESA_DIR / "_meta"

FRONTMATTER_RE = re.compile(r"\A---\s*\n(.*?)\n---\s*\n?(.*)\Z", re.DOTALL)
TOKEN_RE = re.compile(r"[a-z0-9]+")

STOPWORDS = {
    "a", "al", "algo", "algun", "alguna", "algunas", "alguno", "algunos",
    "ante", "antes", "como", "con", "contra", "cual", "cuales", "cuando",
    "cuanta", "cuantas", "cuanto", "cuantos", "de", "del", "desde", "donde",
    "el", "ella", "ellas", "ellos", "en", "entre", "era", "es", "esa", "esas",
    "ese", "eso", "esos", "esta", "estan", "estas", "este", "estos", "fue",
    "ha", "hace", "hacen", "hacer", "hasta", "hay", "la", "las", "le", "les",
    "lo", "los", "mas", "me", "mi", "mis", "muy", "no", "nos", "o", "para",
    "pero", "poco", "por", "puede", "pueden", "puedo", "que", "quien",
    "quienes", "se", "segun", "ser", "si", "sin", "sobre", "solo", "son",
    "su", "sus", "tambien", "te", "tiene", "tienen", "todo", "tu", "tus",
    "u", "un", "una", "unas", "uno", "unos", "y", "ya", "yo",
}


def normalize(text: str) -> str:
    decomposed = unicodedata.normalize("NFD", text.lower())
    return "".join(ch for ch in decomposed if unicodedata.category(ch) != "Mn")


def _stem(token: str) -> str:
    if len(token) > 3 and token.endswith("s"):
        return token[:-1]
    return token


def tokenize(text: str) -> list[str]:
    return [
        _stem(token)
        for token in TOKEN_RE.findall(normalize(text))
        if len(token) > 2 and token not in STOPWORDS
    ]


def _as_iso(value: Any) -> str:
    if isinstance(value, (date, datetime)):
        return value.isoformat()[:10]
    return str(value or "")


def _as_list(value: Any) -> list[str]:
    if value is None:
        return []
    if isinstance(value, (list, tuple)):
        return [str(item) for item in value]
    return [str(value)]


@dataclass(frozen=True)
class Document:
    doc_id: str
    path: Path
    meta: dict[str, Any]
    body: str

    @property
    def title(self) -> str:
        return str(self.meta.get("title", self.doc_id))

    @property
    def description(self) -> str:
        return str(self.meta.get("description", ""))

    @property
    def department(self) -> str:
        return str(self.meta.get("department") or self.doc_id.split("/")[0])

    @property
    def owner(self) -> str:
        return str(self.meta.get("owner", "sin dueño"))

    @property
    def verified(self) -> str:
        return _as_iso(self.meta.get("verified"))

    @property
    def stale_after(self) -> str:
        return _as_iso(self.meta.get("stale_after"))

    @property
    def allowed_groups(self) -> list[str]:
        return _as_list(self.meta.get("allowed_groups"))

    @property
    def sources(self) -> list[str]:
        return _as_list(self.meta.get("sources"))

    @property
    def tags(self) -> list[str]:
        return _as_list(self.meta.get("tags"))

    @property
    def status(self) -> str:
        return str(self.meta.get("status", "vigente")).strip().lower()

    @property
    def searchable_text(self) -> str:
        return "\n".join([self.title, self.description, " ".join(self.tags), self.body])


def parse_document(path: Path, empresa_dir: Path) -> Document | None:
    raw = path.read_text(encoding="utf-8")
    match = FRONTMATTER_RE.match(raw)
    if not match:
        return None
    meta = yaml.safe_load(match.group(1)) or {}
    if not isinstance(meta, dict) or "type" not in meta:
        return None
    doc_id = path.relative_to(empresa_dir).with_suffix("").as_posix()
    return Document(doc_id=doc_id, path=path, meta=meta, body=match.group(2).strip())


def load_documents(empresa_dir: Path = EMPRESA_DIR) -> list[Document]:
    docs: list[Document] = []
    for path in sorted(empresa_dir.rglob("*.md")):
        rel = path.relative_to(empresa_dir)
        if "_meta" in rel.parts or path.name == "index.md":
            continue
        doc = parse_document(path, empresa_dir)
        if doc is not None:
            docs.append(doc)
    return docs


def load_users(meta_dir: Path) -> dict[str, dict[str, Any]]:
    path = meta_dir / "grupos.yaml"
    if not path.exists():
        return {}
    data = yaml.safe_load(path.read_text(encoding="utf-8")) or {}
    users: dict[str, dict[str, Any]] = {}
    for email, info in (data.get("usuarios") or {}).items():
        info = info or {}
        key = str(email).strip().lower()
        users[key] = {
            "email": key,
            "nombre": str(info.get("nombre", email)),
            "cargo": str(info.get("cargo", "")),
            "grupos": _as_list(info.get("grupos")),
        }
    return users


def append_jsonl(path: Path, event: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    enriched = {
        "timestamp": datetime.now(timezone.utc).astimezone().isoformat(timespec="seconds"),
        **event,
    }
    with path.open("a", encoding="utf-8") as fh:
        fh.write(json.dumps(enriched, ensure_ascii=False) + "\n")


def stale_check(doc: Document, today: date | None = None) -> tuple[bool, str]:
    today = today or date.today()
    if not doc.stale_after:
        return False, "sin fecha de vigencia"
    try:
        due = date.fromisoformat(doc.stale_after[:10])
    except ValueError:
        return False, f"fecha de vigencia inválida ({doc.stale_after})"
    if due < today:
        days = (today - due).days
        return True, (
            f"VENCIDO: stale_after {due.isoformat()} (venció hace {days} días). "
            f"Documento potencialmente desactualizado; verificar con {doc.owner}"
        )
    return False, f"vigente hasta {due.isoformat()}"


def best_snippet(body: str, query_terms: set[str], max_chars: int = 420) -> str:
    blocks = [block.strip() for block in re.split(r"\n\s*\n", body) if block.strip()]
    scored: list[tuple[int, int, int, str]] = []
    for index, block in enumerate(blocks):
        overlap = len(set(tokenize(block)) & query_terms)
        scored.append((overlap, -index, index, block))
    scored.sort(reverse=True)

    picked: list[str] = []
    total = 0
    for overlap, _, _, block in scored:
        if not picked and overlap == 0:
            break
        if picked and (overlap == 0 or total + len(block) > max_chars):
            break
        picked.append(block)
        total += len(block)

    text = " ".join(picked) if picked else (blocks[0] if blocks else body)
    text = re.sub(r"\s+", " ", text).strip()
    if len(text) > max_chars:
        text = text[: max_chars - 1].rstrip() + "…"
    return text


class BaseViva:
    """Capa de acceso: filtra por permisos del usuario antes de buscar o leer."""

    def __init__(
        self,
        user_email: str,
        empresa_dir: Path | str = EMPRESA_DIR,
        today: date | None = None,
    ) -> None:
        self.empresa_dir = Path(empresa_dir)
        self.meta_dir = self.empresa_dir / "_meta"
        self.today = today or date.today()
        users = load_users(self.meta_dir)
        self.user_email = (user_email or "").strip().lower()
        user = users.get(self.user_email)
        self.known_user = user is not None
        self.user = user or {
            "email": self.user_email,
            "nombre": "Usuario desconocido",
            "cargo": "",
            "grupos": [],
        }
        self.groups: list[str] = list(self.user["grupos"])

    # --- permisos ---

    def can_access(self, doc: Document) -> bool:
        return bool(set(self.groups) & set(doc.allowed_groups))

    def accessible_docs(self) -> list[Document]:
        return [
            doc
            for doc in load_documents(self.empresa_dir)
            if doc.status == "vigente" and self.can_access(doc)
        ]

    # --- herramientas ---

    def whoami(self) -> str:
        return "\n".join(
            [
                f"Usuario: {self.user['nombre']}",
                f"Email: {self.user_email}",
                f"Cargo: {self.user['cargo']}",
                f"Grupos: {', '.join(self.groups) or 'ninguno'}",
                f"Documentos accesibles: {len(self.accessible_docs())}",
            ]
        )

    def list_documents(self, department: str | None = None) -> str:
        docs = self.accessible_docs()
        if department:
            wanted = department.strip().lower()
            docs = [doc for doc in docs if doc.department.lower() == wanted]
        self._audit("list_documents", {"department": department}, [d.doc_id for d in docs], "ok")
        if not docs:
            return "No hay documentos disponibles para tu usuario con esos filtros."
        lines = [
            f"Documentos visibles para {self.user['nombre']} ({self.user_email}) · grupos: {', '.join(self.groups) or 'ninguno'}",
            "",
        ]
        for doc in docs:
            stale, stale_msg = stale_check(doc, self.today)
            flag = "VENCIDO" if stale else "vigente"
            lines.append(
                f"- {doc.doc_id} · {doc.title} · área: {doc.department} · verificado: {doc.verified} · {flag} ({stale_msg})"
            )
        return "\n".join(lines)

    def search(self, query: str, department: str | None = None, limit: int = 3) -> str:
        query = (query or "").strip()
        limit = max(1, min(int(limit or 3), 10))
        docs = self.accessible_docs()
        if department:
            wanted = department.strip().lower()
            docs = [doc for doc in docs if doc.department.lower() == wanted]
        query_terms = tokenize(query)
        ranked = self._rank(docs, query_terms)[:limit]
        args = {"query": query, "department": department, "limit": limit}

        if not ranked:
            self._log_gap(query, motivo="sin resultados en documentos accesibles")
            self._audit("search_knowledge", args, [], "sin_resultados")
            return "\n".join(
                [
                    f"Sin resultados para: «{query}»",
                    f"Usuario: {self.user['nombre']} ({self.user_email}) · Grupos: {', '.join(self.groups) or 'ninguno'}",
                    "",
                    "No se encontró información en los documentos a los que tienes acceso.",
                    "La consulta quedó registrada como hueco en _meta/gaps.jsonl.",
                    "Indica al usuario que no hay información disponible y que no inventes una respuesta. "
                    "Si la pregunta parece pertenecer a otra área, sugiere consultarla con esa área.",
                ]
            )

        lines = [
            f"Usuario: {self.user['nombre']} ({self.user_email}) · Grupos: {', '.join(self.groups) or 'ninguno'}",
            f"Consulta: «{query}» · Resultados: {len(ranked)}",
            "",
        ]
        terms = set(query_terms)
        for position, (doc, _score) in enumerate(ranked, start=1):
            stale, stale_msg = stale_check(doc, self.today)
            try:
                rel_path = doc.path.relative_to(self.empresa_dir.parent).as_posix()
            except ValueError:
                rel_path = doc.doc_id
            lines.extend(
                [
                    f"[{position}] {doc.title}",
                    f"    id: {doc.doc_id}",
                    f"    área: {doc.department}",
                    f"    descripción: {doc.description}",
                    f"    dueño: {doc.owner}",
                    f"    verificado: {doc.verified}",
                    f"    vigencia: {stale_msg}",
                    f"    fuente: {', '.join(doc.sources) or 'n/d'}",
                    f"    documento: {rel_path}",
                    f"    extracto: {best_snippet(doc.body, terms)}",
                    "",
                ]
            )
            if stale:
                lines.append(
                    "    ADVERTENCIA: este resultado está VENCIDO; debes decírselo al usuario y recomendar confirmar con el dueño."
                )
                lines.append("")

        self._audit("search_knowledge", args, [doc.doc_id for doc, _ in ranked], "ok")
        return "\n".join(lines).rstrip()

    def get_document(self, doc_id: str) -> str:
        wanted = (doc_id or "").strip().lower().removesuffix(".md")
        if wanted.startswith("empresa/"):
            wanted = wanted[len("empresa/") :]
        docs = {doc.doc_id.lower(): doc for doc in load_documents(self.empresa_dir)}
        doc = docs.get(wanted)

        if doc is None or not self.can_access(doc):
            outcome = "acceso_denegado" if doc is not None else "no_existe"
            self._audit("get_document", {"doc_id": doc_id}, [], outcome)
            return (
                "No tienes acceso a ese documento o no existe. "
                "No reveles información sobre documentos restringidos; indica que no cuentas con permiso."
            )

        stale, stale_msg = stale_check(doc, self.today)
        self._audit("get_document", {"doc_id": doc_id}, [doc.doc_id], "ok")
        header = [
            f"Documento: {doc.title}",
            f"id: {doc.doc_id}",
            f"área: {doc.department} · dueño: {doc.owner}",
            f"verificado: {doc.verified} · vigencia: {stale_msg}",
            f"fuente: {', '.join(doc.sources) or 'n/d'}",
        ]
        if doc.status != "vigente":
            header.append(f"ESTADO: {doc.status.upper()} (documento retirado; no debe usarse como vigente)")
        if stale:
            header.append("ADVERTENCIA: documento VENCIDO; avisar al usuario y recomendar confirmar con el dueño.")
        return "\n".join(header) + "\n\n" + doc.body

    def report_gap(self, query: str, motivo: str = "") -> str:
        query = (query or "").strip()
        self._log_gap(query, motivo=(motivo or "reportado por el agente").strip())
        self._audit("report_gap", {"query": query, "motivo": motivo}, [], "ok")
        return (
            f"Hueco registrado: «{query}». "
            "El equipo de la base lo revisará para agregar o corregir el documento correspondiente."
        )

    # --- interno ---

    def _log_gap(self, query: str, motivo: str) -> None:
        append_jsonl(
            self.meta_dir / "gaps.jsonl",
            {
                "user": self.user_email,
                "grupos": self.groups,
                "query": query,
                "motivo": motivo,
            },
        )

    def _audit(self, tool: str, args: dict[str, Any], result_docs: list[str], outcome: str) -> None:
        append_jsonl(
            self.meta_dir / "audit.jsonl",
            {
                "user": self.user_email,
                "groups": self.groups,
                "tool": tool,
                "args": args,
                "result_docs": result_docs,
                "outcome": outcome,
            },
        )

    @staticmethod
    def _rank(docs: list[Document], query_terms: list[str]) -> list[tuple[Document, float]]:
        if not docs or not query_terms:
            return []
        unique_terms = list(dict.fromkeys(query_terms))
        tokens_by_doc = {doc.doc_id: tokenize(doc.searchable_text) for doc in docs}
        doc_count = len(docs)
        avg_len = sum(len(tokens) for tokens in tokens_by_doc.values()) / doc_count
        doc_freq = {
            term: sum(1 for tokens in tokens_by_doc.values() if term in set(tokens))
            for term in unique_terms
        }
        k1, b = 1.5, 0.75
        scored: list[tuple[Document, float]] = []
        for doc in docs:
            tokens = tokens_by_doc[doc.doc_id]
            counts = Counter(tokens)
            matched = sum(1 for term in unique_terms if counts.get(term))
            # El documento debe cubrir al menos la mitad de los términos de la consulta
            # (evita resultados por coincidencias accidentales como "gerente" o "tope").
            if matched < max(1, math.ceil(len(unique_terms) / 2)):
                continue
            doc_len = len(tokens) or 1
            score = 0.0
            for term in unique_terms:
                freq = counts.get(term, 0)
                if not freq:
                    continue
                idf = math.log(1 + (doc_count - doc_freq[term] + 0.5) / (doc_freq[term] + 0.5))
                score += idf * (freq * (k1 + 1)) / (freq + k1 * (1 - b + b * doc_len / avg_len))
            if score > 0:
                scored.append((doc, score))
        scored.sort(key=lambda item: item[1], reverse=True)
        return scored
