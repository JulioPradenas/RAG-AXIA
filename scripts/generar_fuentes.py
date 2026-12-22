"""Genera los PDFs sintéticos de fuentes/ (documentos originales de la empresa ficticia).

Uso:
    uv run --with reportlab scripts/generar_fuentes.py
"""

from __future__ import annotations

from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import cm
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

REPO_DIR = Path(__file__).resolve().parent.parent
OUT_DIR = REPO_DIR / "fuentes"

styles = getSampleStyleSheet()
TITLE = ParagraphStyle("TitleES", parent=styles["Title"], fontSize=18, leading=22, textColor=colors.HexColor("#1F3A5F"), alignment=0, spaceAfter=4)
SUBTITLE = ParagraphStyle("SubtitleES", parent=styles["Normal"], fontSize=9, textColor=colors.HexColor("#555555"), spaceAfter=14)
H2 = ParagraphStyle("H2ES", parent=styles["Heading2"], fontSize=12, leading=15, textColor=colors.HexColor("#1F3A5F"), spaceBefore=10, spaceAfter=4)
BODY = ParagraphStyle("BodyES", parent=styles["BodyText"], fontSize=9.5, leading=13, spaceAfter=4)
LI = ParagraphStyle("LiES", parent=BODY, leftIndent=12, bulletIndent=2, spaceAfter=2)


def build_pdf(filename: str, title: str, meta: str, blocks: list[tuple]) -> None:
    path = OUT_DIR / filename
    doc = SimpleDocTemplate(
        str(path),
        pagesize=letter,
        leftMargin=2.2 * cm,
        rightMargin=2.2 * cm,
        topMargin=2.0 * cm,
        bottomMargin=2.0 * cm,
        title=title,
        author="Transportes Andes SpA (empresa ficticia)",
    )
    story = [
        Paragraph("TRANSPORTES ANDES SpA - DOCUMENTO INTERNO SINTETICO", SUBTITLE),
        Paragraph(title, TITLE),
        Paragraph(meta, SUBTITLE),
    ]
    for block in blocks:
        kind = block[0]
        if kind == "h2":
            story.append(Paragraph(block[1], H2))
        elif kind == "p":
            story.append(Paragraph(block[1], BODY))
        elif kind == "ul":
            for item in block[1]:
                story.append(Paragraph(item, LI, bulletText="•"))
        elif kind == "table":
            rows = block[1]
            table = Table(rows, colWidths=[6.5 * cm, 6.5 * cm] if len(rows[0]) == 2 else None)
            table.setStyle(
                TableStyle(
                    [
                        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                        ("FONTSIZE", (0, 0), (-1, -1), 9),
                        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#E6EDF5")),
                        ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#B0BEC5")),
                        ("VALIGN", (0, 0), (-1, -1), "TOP"),
                        ("TOPPADDING", (0, 0), (-1, -1), 3),
                        ("BOTTOMPADDING", (0, 0), (-1, -1), 3),
                    ]
                )
            )
            story.append(Spacer(1, 4))
            story.append(table)
            story.append(Spacer(1, 6))
    doc.build(story)
    print(f"generado: fuentes/{filename}")


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    synthetic = "Documento sintetico para demostracion. Cualquier parecido con la realidad es coincidencia."

    build_pdf(
        "politica-descuentos.pdf",
        "Politica de descuentos comerciales",
        f"Area: Comercial · Version: noviembre 2026 · Dueno: Gerencia Comercial · {synthetic}",
        [
            ("h2", "1. Regla general"),
            ("p", "La tarifa lista es el precio oficial de Transportes Andes SpA. Todo descuento se aplica sobre la tarifa lista y debe quedar registrado en la cotizacion y en el CRM."),
            ("h2", "2. Topes por rol"),
            ("table", [
                ["Rol", "Descuento maximo sin aprobacion"],
                ["Ejecutivo comercial", "10% (hasta 20% con aprobacion del Gerente Comercial)"],
                ["Gerente Comercial", "20% (sobre 20%: Gerente General y Comite Comercial)"],
                ["Gerente General", "25% en casos excepcionales"],
            ]),
            ("h2", "3. Descuentos por volumen"),
            ("ul", [
                "Clientes con mas de 50 despachos al mes: hasta 5 puntos adicionales con aprobacion del Gerente Comercial.",
                "Contratos anuales: evaluacion caso a caso, no acumulable con otros descuentos.",
            ]),
            ("h2", "4. Cuando no se aplica descuento"),
            ("ul", [
                "Servicios adicionales: bodegaje, seguro de carga y embalaje especial.",
                "Clientes nuevos con facturas impagas o en cobranza judicial.",
            ]),
            ("h2", "5. Clientes nuevos"),
            ("p", "Un cliente nuevo puede recibir hasta 10% de descuento en su primer contrato, siempre que firme las condiciones de venta y pague el anticipo correspondiente."),
            ("h2", "6. Registro"),
            ("p", "Cada descuento debe indicar en la cotizacion: porcentaje, aprobador y fecha. Sin esos datos el descuento no es valido."),
        ],
    )

    build_pdf(
        "condiciones-de-venta.pdf",
        "Condiciones de venta y medios de pago",
        f"Area: Comercial · Version: octubre 2026 · Dueno: Gerencia Comercial · {synthetic}",
        [
            ("h2", "Formas de pago"),
            ("ul", [
                "Transferencia bancaria a la cuenta corriente de la empresa.",
                "Credito a 30 dias desde la emision de la factura, solo con linea de credito aprobada por Finanzas.",
                "Clientes nuevos: 50% de anticipo al confirmar la orden y 50% contra entrega.",
            ]),
            ("h2", "Facturacion"),
            ("ul", [
                "La facturacion se emite el ultimo dia habil del mes.",
                "La factura electronica se envia al correo registrado en el CRM.",
            ]),
            ("h2", "Recargos por mora"),
            ("ul", [
                "Recargo de 1,5% mensual sobre el saldo adeudado.",
                "A los 30 dias de mora se bloquean nuevos despachos.",
                "La cobranza judicial se inicia a los 90 dias.",
            ]),
            ("h2", "Solicitud de credito"),
            ("p", "Comercial envia la solicitud a Finanzas con la carpeta tributaria y dos referencias comerciales. Finanzas responde en un plazo de 3 dias habiles."),
        ],
    )

    build_pdf(
        "procedimiento-despacho.pdf",
        "Procedimiento de despacho de carga",
        f"Area: Operaciones · Version: diciembre 2026 · Dueno: Jefatura de Operaciones · {synthetic}",
        [
            ("h2", "Pasos"),
            ("ul", [
                "1. Recepcion de la orden: el ejecutivo comercial crea la orden en el CRM y adjunta orden de compra y guia de despacho. Para despacho el mismo dia, la orden debe ingresar antes de las 11:00.",
                "2. Verificacion documental: Operaciones revisa orden de compra, guia de despacho y direccion de entrega. Si falta antecedentes, devuelve al comercial en menos de 2 horas.",
                "3. Asignacion de camion y chofer: el jefe de turno asigna el vehiculo (minimo 8 toneladas para carga consolidada) y confirma al chofer.",
                "4. Control de salida: pesaje en bascula, registro fotografico de la carga, sello de seguridad y firma del chofer.",
                "5. Entrega: el chofer sube el acta de entrega y la guia firmada al sistema. Operaciones la envia al cliente en un plazo maximo de 24 horas.",
            ]),
            ("h2", "Plazos"),
            ("table", [
                ["Situacion", "Plazo de despacho"],
                ["Orden recibida antes de las 11:00", "Mismo dia"],
                ["Orden recibida despues de las 11:00", "Siguiente dia habil"],
                ["Carga consolidada (mas de 8 toneladas)", "Coordinar con 24 horas de anticipacion"],
            ]),
            ("h2", "Escalamiento"),
            ("p", "Si una orden no puede despacharse en el plazo comprometido, el jefe de turno avisa al jefe de Operaciones y al ejecutivo comercial a cargo el mismo dia."),
        ],
    )

    build_pdf(
        "protocolo-seguridad-bodega.pdf",
        "Protocolo de seguridad en bodega",
        f"Area: Operaciones · Version: septiembre 2026 · Dueno: Prevencion de Riesgos · {synthetic}",
        [
            ("h2", "Elementos de proteccion personal"),
            ("ul", [
                "Casco, chaleco reflectante y zapatos de seguridad obligatorios para todas las personas en bodega, incluidos visitantes.",
                "Guantes de manipulacion para carga y descarga manual.",
                "Proteccion auditiva en la zona de gruas horquilla.",
            ]),
            ("h2", "Reglas de transito interno"),
            ("ul", [
                "Velocidad maxima de camiones y gruas horquilla dentro de la bodega: 10 km/h.",
                "Los peatones circulan solo por zonas demarcadas.",
                "Prohibido usar el celular al operar maquinaria o gruas horquilla.",
            ]),
            ("h2", "Prohibiciones"),
            ("ul", [
                "Prohibido fumar en toda la bodega y en los patios de maniobra.",
                "No se permite el ingreso de alimentos a la zona de carga.",
            ]),
            ("h2", "Incidentes y emergencias"),
            ("ul", [
                "Todo incidente, incluso sin lesiones, se reporta al prevencionista de riesgos en menos de 24 horas.",
                "Los extintores se revisan mensualmente; las salidas de emergencia permanecen despejadas.",
                "Se realizan dos simulacros de evacuacion al ano.",
            ]),
            ("h2", "Visitantes"),
            ("p", "Todo visitante se registra en recepcion, usa EPP y es acompanado por un trabajador de la empresa durante toda su permanencia."),
        ],
    )

    build_pdf(
        "mantencion-flota.pdf",
        "Plan de mantención de la flota",
        f"Area: Operaciones · Version: abril 2026 · Dueno: Jefatura de Operaciones · {synthetic}",
        [
            ("h2", "Mantención preventiva"),
            ("ul", [
                "Mantención preventiva cada 15.000 kilómetros o 3 meses, lo que ocurra primero.",
                "Cambio de aceite y filtros cada 15.000 kilómetros.",
                "Revisión de frenos y neumáticos cada 10.000 kilómetros; rotación de neumáticos en cada mantención preventiva.",
                "Revisión de luces, bocina y frenos antes de cada viaje largo.",
            ]),
            ("h2", "Documentación del vehículo"),
            ("ul", [
                "Revisión técnica y permiso de circulación al día.",
                "Seguro obligatorio y seguro de carga vigentes.",
                "Cada mantención se registra en la hoja de vida del camión (planilla de flota).",
            ]),
            ("h2", "Talleres"),
            ("ul", [
                "Solo se autoriza trabajo en talleres homologados. Taller principal: Taller Andes Ltda.",
                "Reparaciones sobre 5 UF requieren cotización previa y aprobación de la Jefatura de Operaciones.",
            ]),
            ("h2", "Responsables"),
            ("ul", [
                "Jefatura de Operaciones: cumple el calendario y autoriza reparaciones.",
                "Jefe de turno: verifica el estado del camión antes de asignarlo.",
            ]),
        ],
    )

    build_pdf(
        "politica-gastos-viaticos.pdf",
        "Política de gastos y viáticos",
        f"Area: Finanzas · Version: diciembre 2026 · Dueno: Gerencia de Finanzas · {synthetic}",
        [
            ("h2", "Topes diarios de viático"),
            ("p", "Aplica a viajes nacionales por trabajo. El viático cubre alojamiento y alimentación."),
            ("table", [
                ["Rol", "Tope diario de viático"],
                ["Ejecutivos y supervisores", "$35.000"],
                ["Jefes de área", "$45.000"],
                ["Gerentes de área", "$55.000"],
                ["Gerente de Finanzas", "$60.000"],
                ["Gerente General", "$70.000"],
            ]),
            ("h2", "Gastos de viaje"),
            ("ul", [
                "Pasajes y alojamiento se compran por la agencia de viajes de la empresa.",
                "El tope diario de viático del Gerente de Finanzas es de $60.000. Además, puede aprobar gastos de viaje de su equipo hasta $500.000 por viaje.",
                "Los gastos de viaje del propio Gerente de Finanzas requieren aprobación del Gerente General.",
                "Gastos sobre $100.000 requieren boleta o factura y visto bueno del jefe directo; sobre $500.000, aprobación de la Gerencia del área.",
            ]),
            ("h2", "Anticipos y rendición"),
            ("ul", [
                "Se puede solicitar un anticipo de hasta 50% del viático estimado, con 5 días hábiles de anticipación.",
                "La rendición se presenta dentro de 5 días hábiles desde el regreso, con boletas y formulario.",
                "Sin rendición no se aprueba un nuevo anticipo.",
            ]),
            ("h2", "Excepciones"),
            ("p", "Cualquier excepción a los topes debe ser aprobada por escrito por el Gerente de Finanzas."),
        ],
    )

    build_pdf(
        "politica-credito-cobranza.pdf",
        "Política de crédito y cobranza",
        f"Area: Finanzas · Version: noviembre 2026 · Dueno: Gerencia de Finanzas · {synthetic}",
        [
            ("h2", "Línea de crédito"),
            ("ul", [
                "Estándar: hasta 30 días desde la emisión de la factura, para clientes con al menos 6 meses de relación y sin mora.",
                "Clientes nuevos: sin línea de crédito; pagan 50% de anticipo y 50% contra entrega.",
                "Excepciones: el Gerente de Finanzas puede aprobar líneas de hasta 60 días para clientes estratégicos.",
            ]),
            ("h2", "Evaluación del cliente"),
            ("p", "Finanzas revisa carpeta tributaria, dos referencias comerciales e historial de pago. La respuesta al área comercial se entrega en 3 días hábiles."),
            ("h2", "Mora"),
            ("ul", [
                "Recargo de 1,5% mensual sobre el saldo adeudado.",
                "A los 30 días de mora se bloquean nuevos despachos y se avisa a Comercial.",
                "A los 90 días se inicia cobranza judicial.",
                "A los 180 días se castiga como incobrable, con aprobación del Gerente General.",
            ]),
            ("h2", "Contacto"),
            ("p", "Consultas de cobranza: cobranza@transportesandes.cl"),
        ],
    )

    build_pdf(
        "banda-salarial.pdf",
        "Bandas salariales 2027",
        f"Area: Gerencia · Version: diciembre 2026 · Dueno: Gerencia de Personas · CONFIDENCIAL · {synthetic}",
        [
            ("p", "Aplica a todas las áreas de Transportes Andes SpA: Comercial, Operaciones, Finanzas y Personas."),
            ("h2", "Bandas de referencia"),
            ("table", [
                ["Nivel de cargo", "Rango de renta líquida mensual (CLP)"],
                ["Analista / Ejecutivo", "$1.200.000 - $1.800.000"],
                ["Jefe de área", "$2.200.000 - $3.000.000"],
                ["Gerente de área", "$3.800.000 - $5.200.000"],
                ["Gerente General", "$7.000.000 - $9.500.000"],
            ]),
            ("h2", "Ajustes"),
            ("ul", [
                "Reajuste anual: IPC + mérito de hasta 3%.",
                "Evaluación de desempeño bajo lo esperado: sin reajuste por mérito.",
                "Promociones a jefatura: tramo inferior de la banda hasta completar un año en el cargo.",
            ]),
            ("h2", "Confidencialidad"),
            ("p", "Documento de acceso exclusivo de Gerencia y Personas. No se comparte con jefaturas ni trabajadores sin autorización previa de Gerencia de Personas."),
        ],
    )


if __name__ == "__main__":
    main()
