# Base Viva — demo para Jorge

Demo funcional y acotada de una **Base Viva**: el conocimiento de una empresa ordenado por departamentos en un repo de GitHub y expuesto a Claude (o cualquier cliente MCP) mediante un servidor MCP que **respeta permisos por grupo**.

- Empresa ficticia: **Transportes Andes SpA** (120 trabajadores, transporte y logística).
- Datos, nombres, montos y PDFs: **100 % sintéticos**.
- Duración de la demo: 5 a 8 minutos.

## Qué demuestra

1. Base ordenada por área en GitHub, con dueño, fecha de verificación, vigencia y fuente PDF.
2. **Permisos:** un usuario de Comercial solo obtiene documentos de Comercial; si pregunta por Finanzas o Gerencia, no hay resultados.
3. **Respuestas con cita:** título, id, fecha de verificación y fuente.
4. **Documento vencido:** `operaciones/mantencion-flota` está vencido (`stale_after: 2026-11-01`) y el conector lo advierte.
5. **No inventa:** una pregunta sin documento devuelve "sin resultados" y queda registrada como hueco.
6. **Actualización en vivo:** editar un `.md` se refleja en la siguiente búsqueda, sin reiniciar el servidor.
7. **Auditoría:** cada búsqueda o lectura queda en `empresa/_meta/audit.jsonl`.

## Estructura

```
base-viva-demo/
├── README.md
├── GUION-DEMO.md                  # guion paso a paso para presentar a Jorge
├── empresa/                       # capa curada (el "golden record")
│   ├── index.md
│   ├── comercial/                 # 2 documentos (política de descuentos, condiciones de venta)
│   ├── operaciones/               # 3 documentos (despacho, seguridad, mantención VENCIDA)
│   ├── finanzas/                  # 2 documentos (gastos y viáticos, crédito y cobranza)
│   ├── gerencia/                  # 1 documento restringido (bandas salariales)
│   └── _meta/
│       ├── grupos.yaml            # usuario demo → grupos (simula Entra ID / Google Workspace)
│       ├── audit.jsonl            # bitácora de consultas
│       └── gaps.jsonl             # preguntas sin respuesta
├── fuentes/                       # 8 PDFs sintéticos (documentos originales)
├── scripts/
│   └── generar_fuentes.py         # regenera los PDFs con reportlab
└── mcp-server/
    ├── base.py                    # carga, permisos, búsqueda BM25, auditoría
    ├── server.py                  # servidor MCP (stdio)
    ├── check_base.py              # valida frontmatter, fuentes y vencidos
    ├── test_demo.py               # prueba de humo de los 7 escenarios
    ├── pyproject.toml
    ├── claude_desktop_config.example.json
    └── opencode.example.jsonc
```

## Usuarios demo

| `DEMO_USER` | Nombre | Cargo | Grupos |
| --- | --- | --- | --- |
| `demo.comercial@transportesandes.cl` | Camila Rojas | Ejecutiva Comercial | comercial |
| `demo.finanzas@transportesandes.cl` | Rodrigo Pérez | Analista de Finanzas | finanzas |
| `demo.operaciones@transportesandes.cl` | Paula Muñoz | Jefa de Operaciones | operaciones |
| `demo.gerencia@transportesandes.cl` | Marcela Soto | Gerente de Personas | gerencia |
| `demo.gerente.general@transportesandes.cl` | Andrés Díaz | Gerente General | todas |

## Cómo se corre

Requisitos: [`uv`](https://docs.astral.sh/uv/) y Claude Desktop (o OpenCode).

### 1. Validar la base y correr la prueba de humo

```sh
cd base-viva-demo
uv run --directory mcp-server check_base.py   # valida frontmatter, fuentes y vencidos
uv run --directory mcp-server test_demo.py    # prueba los 7 escenarios sin necesitar Claude
```

`check_base.py` debe mostrar 8 documentos, 0 errores y 1 vencido (`operaciones/mantencion-flota`).
`test_demo.py` debe terminar con `RESULTADO: TODO OK`.

### 2. Conectar a Claude Desktop (macOS)

Edita `~/Library/Application Support/Claude/claude_desktop_config.json` y agrega esta entrada **dentro de `mcpServers`** (sin borrar lo que ya haya):

```json
{
  "mcpServers": {
    "base-viva": {
      "command": "/Users/julio/.local/bin/uv",
      "args": [
        "run",
        "--directory",
        "/Users/julio/Documents/RAG-AXIA/base-viva-demo/mcp-server",
        "server.py"
      ],
      "env": {
        "DEMO_USER": "demo.comercial@transportesandes.cl"
      }
    }
  }
}
```

Cierra Claude Desktop por completo (`Cmd+Q`) y vuelve a abrirlo. En una conversación nueva deben aparecer las herramientas `search_knowledge`, `get_document`, `list_documents`, `whoami` y `report_gap`.

**Para cambiar de usuario:** edita `DEMO_USER`, guarda y reinicia Claude Desktop (`Cmd+Q` → abrir). Cada usuario es una persona distinta con permisos distintos.

### 3. Conectar a OpenCode (opcional)

```sh
opencode mcp add base-viva \
  --env DEMO_USER=demo.comercial@transportesandes.cl \
  -- /Users/julio/.local/bin/uv run --directory /Users/julio/Documents/RAG-AXIA/base-viva-demo/mcp-server server.py

opencode mcp list
```

O a mano en `opencode.jsonc` (V2):

```jsonc
{
  "mcp": {
    "servers": {
      "base-viva": {
        "type": "local",
        "command": ["/Users/julio/.local/bin/uv", "run", "--directory", "/Users/julio/Documents/RAG-AXIA/base-viva-demo/mcp-server", "server.py"],
        "environment": { "DEMO_USER": "demo.comercial@transportesandes.cl" }
      }
    }
  }
}
```

Cambiar `DEMO_USER` y guardar recarga el servidor automáticamente.

### 4. Demo de "base viva" (sin reiniciar)

Con Claude abierto, edita por ejemplo `empresa/comercial/politica-descuentos.md` y cambia `10%` por `12%`. Vuelve a preguntar en la misma conversación: la siguiente búsqueda ya devuelve `12%`. Después revierte el archivo.

## Guion de la demo

Ver [`GUION-DEMO.md`](GUION-DEMO.md).

## Cómo se ve en un cliente real

| En esta demo | En un cliente |
| --- | --- |
| Repo público en GitHub | Repo privado en la organización GitHub del cliente |
| `DEMO_USER` + `_meta/grupos.yaml` | Login SSO; `allowed_groups` mapeado a grupos de Microsoft Entra ID o Google Workspace |
| Servidor MCP local (stdio) | MCP remoto con HTTPS + OAuth, en la nube del cliente o hosting barato |
| Claude Desktop en tu Mac | Cuentas Claude Pro/Team del cliente + conector |
| `check_base.py` manual | Workflow programado (GitHub Actions) que valida, detecta cambios en las fuentes y avisa vencidos |
| PDFs en `fuentes/` | SharePoint / Drive / Notion del cliente como origen |

**Fuera del MVP (se dice en la demo, no se construye):** SSO real, OAuth, búsqueda semántica/vectorial, conectores a Teams/SAP/CRM, panel de administración y despliegue en nube.

## Notas

- Los PDFs de `fuentes/` se regeneran con `uv run --with reportlab scripts/generar_fuentes.py`.
- Las bitácoras `audit.jsonl` y `gaps.jsonl` crecen con cada demo; para limpiarlas deja los archivos vacíos.
- Servidor escrito con `mcp` SDK v2 (`from mcp.server.mcpserver import MCPServer`).
