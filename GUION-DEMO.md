# Guion de demo — "Base Viva" para Jorge

Duración: 5-8 minutos. Datos sintéticos de **Transportes Andes SpA** (120 trabajadores).

## Antes de partir (2 minutos)

1. Abre el repo en GitHub (o en el Finder/editor): muestra `empresa/` con las 4 carpetas y `empresa/_meta/grupos.yaml`.
2. Deja Claude Desktop configurado con `DEMO_USER=demo.comercial@transportesandes.cl` y reiniciado (`Cmd+Q` → abrir).
3. Ten una terminal lista para correr `check_base.py` y mirar las bitácoras:
   ```sh
   cd /Users/julio/Documents/RAG-AXIA/base-viva-demo
   uv run --directory mcp-server check_base.py
   ```
4. Abre en una pestaña `empresa/comercial/politica-descuentos.md` para el paso de actualización en vivo.

## Recorrido

### 1. Encuadre (30 s)

> "Esto es una Base Viva: el conocimiento de la empresa ordenado por área en un repo y conectado a las cuentas Claude de la empresa mediante un conector (MCP). Cada persona solo ve lo que le corresponde y cada respuesta cita el documento oficial."

### 2. Comercial — respuesta con cita (usuario `demo.comercial@transportesandes.cl`)

Pregunta en Claude:

> **¿Qué descuento máximo puedo ofrecer a un cliente nuevo?**

Qué debe pasar:
- Claude llama a `search_knowledge`.
- Responde con **hasta 10%** en el primer contrato, con aprobación/condiciones.
- Cita `comercial/politica-descuentos`, verificado **15-11-2026** y fuente `fuentes/politica-descuentos.pdf`.

Frase para decir: *"Fíjate que no inventa: cita el documento, la fecha de verificación y el PDF original."*

### 3. Comercial — permisos (mismo usuario)

Pregunta:

> **¿Cuál es el tope de gastos de viaje del gerente de finanzas?**

Qué debe pasar:
- Claude llama a `search_knowledge` y recibe **"Sin resultados"**.
- Responde que no encontró información en los documentos a los que tiene acceso (no hay documentos de Finanzas).
- La consulta queda registrada como **hueco** en `gaps.jsonl`.

Opcional, misma idea con Gerencia:

> **¿Cuál es la banda salarial de un jefe de operaciones?** → no hay información.

Frase: *"Comercial no puede ver Finanzas ni Gerencia. El filtro está en el servidor antes de buscar, no en el prompt."*

### 4. Cambiar a Finanzas (usuario `demo.finanzas@transportesandes.cl`)

Edita `DEMO_USER` en `claude_desktop_config.json` y reinicia Claude Desktop (`Cmd+Q` → abrir).

Misma pregunta:

> **¿Cuál es el tope de gastos de viaje del gerente de finanzas?**

Qué debe pasar:
- Responde: **$60.000 diarios** de viático para el Gerente de Finanzas (y puede aprobar gastos de viaje de su equipo hasta $500.000 por viaje).
- Cita `finanzas/politica-gastos-viaticos`, verificado **01-12-2026**.

Frase: *"Misma pregunta, otro usuario: ahora sí aparece, porque su grupo es finanzas."*

### 5. Cambiar a Operaciones (usuario `demo.operaciones@transportesandes.cl`)

Edita `DEMO_USER` y reinicia Claude Desktop.

Pregunta:

> **¿Cada cuántos kilómetros se hace la mantención de la flota?**

Qué debe pasar:
- Responde: cada **15.000 kilómetros o 3 meses**, lo que ocurra primero.
- **Advierte que el documento está VENCIDO**: `stale_after 2026-11-01` (venció hace 51 días) y que debe confirmarse con su dueño.

Frase: *"La base sabe cuándo un documento quedó viejo. No lo esconde: lo advierte."*

### 6. Pregunta sin documento (misma sesión de Operaciones)

> **¿Cuál es la política de vacaciones?**

Qué debe pasar:
- "Sin resultados"; no inventa.
- Queda registrado en `_meta/gaps.jsonl` como documento faltante para revisar en la mantención mensual.

### 7. La base se actualiza en vivo (sin reiniciar Claude)

Con Claude abierto, edita `empresa/comercial/politica-descuentos.md` y cambia `10%` por `12%` (por ejemplo, en "Topes por rol" y en "Clientes nuevos"). Vuelve a preguntar en la conversación actual:

> **¿Qué descuento máximo puedo ofrecer a un cliente nuevo?**

Debe responder **12%** con la misma cita. Luego revierte el archivo a `10%`.

### 8. Cierre en terminal (30 s)

```sh
uv run --directory mcp-server check_base.py
tail -n 5 empresa/_meta/gaps.jsonl
tail -n 5 empresa/_meta/audit.jsonl
```

Muestra:
- `check_base.py`: 8 documentos, 0 errores, **1 vencido** (`operaciones/mantencion-flota`).
- `gaps.jsonl`: consultas que no se pudieron responder.
- `audit.jsonl`: cada búsqueda con usuario, grupos, herramienta, documentos entregados y resultado.

### 9. Frase de cierre

> "Esto mismo, en el cliente: su repo privado, sus grupos de Microsoft o Google en vez de usuarios demo, sus cuentas Claude conectadas al mismo servidor, y una mantención mensual que revisa vencidos, huecos y auditoría. El piloto parte por un área, con 5-6 usuarios."

## Pendientes al terminar la demo (para no ensuciar el repo)

- Revertir `politica-descuentos.md` a `10%`.
- (Opcional) Vaciar `empresa/_meta/audit.jsonl` y `empresa/_meta/gaps.jsonl`:

```sh
: > empresa/_meta/audit.jsonl
: > empresa/_meta/gaps.jsonl
```
