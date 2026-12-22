# Base de Conocimiento — Transportes Andes SpA

> Empresa ficticia creada para una demostración. Todos los datos, nombres, montos y documentos son sintéticos.

Esta es la **capa curada** ("golden record") de la empresa. Cada documento vive en la carpeta de su área y declara en su frontmatter quién es su dueño, desde cuándo está verificado, hasta cuándo vale y qué grupos pueden verlo.

## Áreas

| Área | Documentos |
| --- | --- |
| `comercial/` | [Política de descuentos](comercial/politica-descuentos.md) · [Condiciones de venta](comercial/condiciones-de-venta.md) |
| `operaciones/` | [Procedimiento de despacho](operaciones/procedimiento-despacho.md) · [Protocolo de seguridad en bodega](operaciones/protocolo-seguridad-bodega.md) · [Plan de mantención de la flota](operaciones/mantencion-flota.md) *(vencido)* |
| `finanzas/` | [Política de gastos y viáticos](finanzas/politica-gastos-viaticos.md) · [Política de crédito y cobranza](finanzas/politica-credito-cobranza.md) |
| `gerencia/` | [Bandas salariales 2027](gerencia/banda-salarial.md) *(restringido)* |

## Metadatos

- `_meta/grupos.yaml`: usuarios de demostración y a qué grupos pertenecen.
- `_meta/audit.jsonl`: registro de cada búsqueda o lectura hecha a través del conector.
- `_meta/gaps.jsonl`: preguntas que no se pudieron responder (documento faltante).

## Convenciones del frontmatter

| Campo | Significado |
| --- | --- |
| `type` | Tipo de concepto: `politica`, `procedimiento`, `protocolo`, `plan` |
| `title` / `description` | Título y resumen legibles por personas y agentes |
| `department` | Área dueña del documento (debe coincidir con la carpeta) |
| `owner` | Responsable de validar y actualizar el contenido |
| `sources` | Documento original en `fuentes/` (PDF) |
| `verified` | Fecha en que el dueño validó esta versión |
| `stale_after` | Fecha en que el documento debe revisarse de nuevo |
| `allowed_groups` | Grupos que pueden ver el documento |
| `status` | `vigente` o `retirado` |

## Fuentes originales

Los PDFs en `fuentes/` son los documentos originales (sintéticos). La capa curada resume y ordena su contenido para que lo lean tanto las personas como los agentes.
