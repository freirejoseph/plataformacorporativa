from __future__ import annotations

import tempfile
from pathlib import Path

from PIL import Image, ImageDraw, ImageOps
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.oxml.xmlchemy import OxmlElement
from pptx.util import Inches, Pt


ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "docs" / "Presentacion_Gerencial_Accesos_Digitales_2026-12-25.pptx"
TEMP = Path(tempfile.mkdtemp(prefix="accesos-digitales-resumen-"))

NAVY = "071B33"
DEEP = "041426"
BLUE = "1572BA"
CYAN = "22C7D6"
GREEN = "169A6B"
AMBER = "F6A42D"
VIOLET = "7652C8"
ROSE = "D85A7A"
INK = "17324D"
MUTED = "65768C"
LINE = "D9E4EF"
LIGHT = "F3F7FB"
WHITE = "FFFFFF"
PALE_BLUE = "E8F4FF"
PALE_GREEN = "EAF8F2"
PALE_AMBER = "FFF5DF"
FONT = "Segoe UI"

W = 13.333
H = 7.5

BUILDING = ROOT / "apps" / "platform-ui" / "assets" / "edificio-plastiempaques.png"
PESA = ROOT / "apps" / "portal-corporativo" / "assets" / "pesa.gif"
PESA_WEBP = ROOT / "apps" / "portal-corporativo" / "assets" / "pesa.webp"
PARTNER = ROOT / "apps" / "portal-corporativo" / "assets" / "accesos-digitales.gif"
PORTAL_SCREENSHOT = Path(r"C:\Users\Public\Documents\portal-ui-audit\portal-devengine.png")


def prepared_logo() -> Path:
    if PESA_WEBP.exists():
        output = TEMP / "pesa-logo.png"
        source = Image.open(PESA_WEBP).convert("RGBA")
        width, height = source.size
        side = min(width, height)
        left = (width - side) // 2
        logo = source.crop((left, 0, left + side, side))
        mask = Image.new("L", (side, side), 0)
        ImageDraw.Draw(mask).ellipse((0, 0, side - 1, side - 1), fill=255)
        logo.putalpha(mask)
        logo.save(output)
        return output
    return PESA


PESA_IMAGE = prepared_logo()


def rgb(value: str):
    return RGBColor.from_string(value)


def transparency(shape, value: float):
    solid = shape._element.spPr.find("{http://schemas.openxmlformats.org/drawingml/2006/main}solidFill")
    if solid is None:
        return
    color = solid.find("{http://schemas.openxmlformats.org/drawingml/2006/main}srgbClr")
    if color is None:
        return
    alpha = OxmlElement("a:alpha")
    alpha.set("val", str(int(value * 100000)))
    color.append(alpha)


def rect(slide, x, y, w, h, fill, line=None, rounded=True, alpha=0):
    shape = slide.shapes.add_shape(
        MSO_SHAPE.ROUNDED_RECTANGLE if rounded else MSO_SHAPE.RECTANGLE,
        Inches(x),
        Inches(y),
        Inches(w),
        Inches(h),
    )
    shape.fill.solid()
    shape.fill.fore_color.rgb = rgb(fill)
    if alpha:
        transparency(shape, alpha)
    shape.line.color.rgb = rgb(line or fill)
    if rounded:
        try:
            shape.adjustments[0] = 0.12
        except Exception:
            pass
    return shape


def text(
    slide,
    x,
    y,
    w,
    h,
    value,
    size=14,
    color=INK,
    bold=False,
    align=PP_ALIGN.LEFT,
    valign=MSO_ANCHOR.TOP,
    margin=0.03,
):
    box = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = box.text_frame
    tf.clear()
    tf.word_wrap = True
    tf.margin_left = Inches(margin)
    tf.margin_right = Inches(margin)
    tf.margin_top = Inches(margin)
    tf.margin_bottom = Inches(margin)
    tf.vertical_anchor = valign
    for idx, line in enumerate(str(value).split("\n")):
        p = tf.paragraphs[0] if idx == 0 else tf.add_paragraph()
        p.text = line
        p.alignment = align
        p.space_after = Pt(0)
        p.font.name = FONT
        p.font.size = Pt(size)
        p.font.bold = bold
        p.font.color.rgb = rgb(color)
    return box


def bullets(slide, x, y, w, h, items, size=10, color=INK, after=3):
    box = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = box.text_frame
    tf.clear()
    tf.word_wrap = True
    tf.margin_left = Inches(0.03)
    tf.margin_right = Inches(0.03)
    tf.margin_top = Inches(0.02)
    tf.margin_bottom = Inches(0.02)
    for idx, item in enumerate(items):
        p = tf.paragraphs[0] if idx == 0 else tf.add_paragraph()
        p.text = f"• {item}"
        p.space_after = Pt(after)
        p.font.name = FONT
        p.font.size = Pt(size)
        p.font.color.rgb = rgb(color)
    return box


def notes(slide, value):
    slide.notes_slide.notes_text_frame.text = value


def cover_image(slide, path, darkness=0.82):
    if path.exists():
        image = ImageOps.fit(Image.open(path).convert("RGB"), (1600, 900), method=Image.Resampling.LANCZOS)
        temp = TEMP / "building.jpg"
        image.save(temp, quality=94)
        slide.shapes.add_picture(str(temp), 0, 0, width=Inches(W), height=Inches(H))
        overlay = rect(slide, 0, 0, W, H, NAVY, NAVY, rounded=False)
        transparency(overlay, darkness)
    else:
        rect(slide, 0, 0, W, H, NAVY, NAVY, rounded=False)


def header(slide, kicker, title, subtitle, page):
    rect(slide, 0, 0, W, H, LIGHT, LIGHT, rounded=False)
    rect(slide, 0, 0, W, 0.84, NAVY, NAVY, rounded=False)
    rect(slide, 0, 0.81, W, 0.05, CYAN, CYAN, rounded=False)
    if PESA_IMAGE.exists():
        slide.shapes.add_picture(str(PESA_IMAGE), Inches(0.28), Inches(0.10), width=Inches(0.56))
    text(slide, 0.96, 0.10, 8.5, 0.22, kicker.upper(), 8.5, "9FD8FF", True)
    text(slide, 0.96, 0.30, 10.9, 0.42, title, 22.5, WHITE, True, valign=MSO_ANCHOR.MIDDLE)
    text(slide, 12.05, 0.23, 0.95, 0.34, f"{page:02d}", 12, "BDE8FF", True, PP_ALIGN.RIGHT)
    text(slide, 0.50, 1.01, 12.2, 0.38, subtitle, 11, MUTED)
    rect(slide, 0.48, 7.12, 12.37, 0.012, LINE, LINE, rounded=False)
    text(slide, 0.50, 7.17, 9.2, 0.18, "PLASTIEMPAQUES S.A. · ACCESOS DIGITALES · USO INTERNO", 7.4, MUTED, True)
    text(slide, 11.3, 7.17, 1.5, 0.18, "25 DIC 2026", 7.4, MUTED, True, PP_ALIGN.RIGHT)


def card(slide, x, y, w, h, title, body, accent=CYAN, fill=WHITE, title_size=13, body_size=9.7):
    rect(slide, x, y, w, h, fill, LINE)
    rect(slide, x, y, 0.08, h, accent, accent, rounded=False)
    text(slide, x + 0.18, y + 0.12, w - 0.30, 0.34, title, title_size, INK, True)
    text(slide, x + 0.18, y + 0.51, w - 0.30, h - 0.58, body, body_size, MUTED)


def pill(slide, x, y, w, h, value, fill, color=WHITE, size=8):
    rect(slide, x, y, w, h, fill, fill)
    text(slide, x, y, w, h, value, size, color, True, PP_ALIGN.CENTER, MSO_ANCHOR.MIDDLE)


def table(slide, x, y, w, h, rows, ratios=None, size=9):
    sh = slide.shapes.add_table(len(rows), len(rows[0]), Inches(x), Inches(y), Inches(w), Inches(h))
    tbl = sh.table
    if ratios:
        total = sum(ratios)
        for idx, ratio in enumerate(ratios):
            tbl.columns[idx].width = Inches(w * ratio / total)
    for r, row in enumerate(rows):
        for c, value in enumerate(row):
            cell = tbl.cell(r, c)
            cell.text = str(value)
            cell.margin_left = Inches(0.06)
            cell.margin_right = Inches(0.04)
            cell.margin_top = Inches(0.03)
            cell.margin_bottom = Inches(0.03)
            cell.vertical_anchor = MSO_ANCHOR.MIDDLE
            cell.fill.solid()
            cell.fill.fore_color.rgb = rgb(NAVY if r == 0 else (WHITE if r % 2 else "F6F9FC"))
            for p in cell.text_frame.paragraphs:
                p.space_after = Pt(0)
                p.font.name = FONT
                p.font.size = Pt(size if r else size)
                p.font.bold = r == 0
                p.font.color.rgb = rgb(WHITE if r == 0 else INK)
    return tbl


def crop_portal():
    if not PORTAL_SCREENSHOT.exists():
        return None
    image = Image.open(PORTAL_SCREENSHOT).convert("RGB").crop((0, 0, 1496, 975))
    out = TEMP / "portal.jpg"
    image.save(out, quality=94)
    return out


def slide_01_cover(prs):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    cover_image(slide, BUILDING, 0.84)
    if PESA_IMAGE.exists():
        slide.shapes.add_picture(str(PESA_IMAGE), Inches(0.62), Inches(0.48), width=Inches(0.92))
    text(slide, 0.70, 1.60, 11.5, 0.32, "PLASTIEMPAQUES S.A. · PRESENTACIÓN GERENCIAL RESUMIDA", 10.5, "9FD8FF", True)
    text(slide, 0.70, 2.12, 11.8, 0.92, "Accesos Digitales", 40, WHITE, True)
    text(slide, 0.72, 3.15, 11.7, 0.78, "Transformación digital, procesos, controles, Industria 4.0, Odoo y SYSPRO 6–7–8", 19, "C9DEFF")
    rect(slide, 0.72, 4.32, 11.55, 0.02, CYAN, CYAN, rounded=False)
    text(slide, 0.72, 4.66, 8.5, 0.42, "Resumen ejecutivo y decisiones · 25 de diciembre de 2026", 12.5, WHITE, True)
    for idx, value in enumerate(["12 portales operando", "11 iniciativas", "23/23 línea común", "Inversión por etapas"]):
        pill(slide, 0.72 + idx * 2.80, 5.62, 2.44, 0.40, value, "123B64", "D8F5FF", 8.3)
    if PARTNER.exists():
        slide.shapes.add_picture(str(PARTNER), Inches(11.78), Inches(5.35), width=Inches(0.90))
    notes(slide, "Abrir con una idea: Accesos Digitales ya cuenta con base operativa. Esta versión breve prioriza decisiones, inversión y cierre de procesos.")


def slide_02_summary(prs, page):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    header(slide, "RESUMEN EJECUTIVO", "Lo que ya funciona y lo que debemos cerrar", "Una lectura breve para dirección: capacidades reales, brechas concretas y decisiones.", page)
    metrics = [
        ("12", "portales operando", CYAN),
        ("11", "iniciativas en desarrollo", AMBER),
        ("23/23", "experiencias con línea visual común", GREEN),
        ("53/53", "pruebas del Portal Corporativo", GREEN),
        ("86%", "avance DevEngine", BLUE),
        ("36", "reglas de SecurityIA", VIOLET),
    ]
    for idx, (value, label, accent) in enumerate(metrics):
        x = 0.55 + (idx % 3) * 4.14
        y = 1.48 + (idx // 3) * 0.94
        rect(slide, x, y, 3.84, 0.76, WHITE, LINE)
        rect(slide, x, y, 0.08, 0.76, accent, accent, rounded=False)
        text(slide, x + 0.18, y + 0.10, 1.15, 0.44, value, 20, accent, True)
        text(slide, x + 1.35, y + 0.12, 2.22, 0.42, label, 9.8, INK, True, valign=MSO_ANCHOR.MIDDLE)
    card(
        slide,
        0.55,
        3.60,
        6.02,
        2.95,
        "Base conseguida",
        "• Portales reales en comercial, costos, manufactura, finanzas, RRHH, asistencia, documentos, respaldos y conocimiento.\n"
        "• Administración central de usuarios, roles, módulos, sesiones y auditoría.\n"
        "• SSO y retorno al Portal Corporativo.\n"
        "• SYSPRO/Odoo, SQL Server, PostgreSQL/DW, eventos y APIs.\n"
        "• IA local, agentes, respaldos y DevEngine.",
        GREEN,
        PALE_GREEN,
        13.5,
        9.5,
    )
    card(
        slide,
        6.78,
        3.60,
        6.02,
        2.95,
        "Prioridades gerenciales",
        "• Nombrar dueños de proceso y de datos.\n"
        "• Cerrar crédito, PNC/calidad, control de piso y plan semanal.\n"
        "• Integrar sensores con un socio/integrador Industria 4.0.\n"
        "• Ejecutar migración SYSPRO 6–7–8 con cutover y rollback.\n"
        "• Consolidar controles, auditoría y valor medible.",
        AMBER,
        PALE_AMBER,
        13.5,
        9.5,
    )
    notes(slide, "Dos mensajes: el programa ya tiene capacidades reales; el siguiente reto es cerrar procesos, controles, inversión y propiedad.")


def slide_03_origin(prs, page):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    header(slide, "ACCESOS DIGITALES", "Antecedentes, objetivo y alcance del programa", "De un plan híbrido SYSPRO + Odoo a una operación digital integrada, controlada y medible.", page)
    card(
        slide,
        0.55,
        1.48,
        3.84,
        4.92,
        "Antecedentes",
        "• 2024: plan maestro SYSPRO + Odoo para CRM, RRHH, WMS, B2B y KPI.\n"
        "• Evolución: portales, respaldos, documentos, costos, comercial y manufactura.\n"
        "• 2026: Portal Corporativo, SSO, datos, IA local, agentes y DevEngine.\n"
        "• Nuevo reto: pasar de aplicaciones aisladas a un programa gobernado.",
        BLUE,
        WHITE,
        13.5,
        10.0,
    )
    card(
        slide,
        4.58,
        1.48,
        3.84,
        4.92,
        "Objetivos",
        "• Proteger SYSPRO como núcleo transaccional.\n"
        "• Digitalizar procesos end-to-end.\n"
        "• Ordenar datos maestros y trazabilidad.\n"
        "• Automatizar con reglas y aprobación humana.\n"
        "• Diseñar controles y auditoría desde el proceso.\n"
        "• Demostrar valor con KPI.",
        CYAN,
        WHITE,
        13.5,
        10.0,
    )
    card(
        slide,
        8.61,
        1.48,
        4.16,
        4.92,
        "Alcance de un año",
        "• Comercial, crédito y cliente.\n"
        "• Compras y proveedores.\n"
        "• Planificación, producción y calidad.\n"
        "• Finanzas, costos y cierre.\n"
        "• Personas, asistencia y nómina.\n"
        "• Documentos, respaldos y continuidad.\n"
        "• Datos, IA, seguridad y auditoría.",
        AMBER,
        WHITE,
        13.5,
        9.8,
    )
    notes(slide, "Accesos Digitales es el nombre del programa de transformación. Sus antecedentes están en los planes 2024 y en la evolución real de portales, datos e IA.")


def slide_04_architecture(prs, page):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    header(slide, "ARQUITECTURA Y NÚCLEO", "SYSPRO 6–7–8, Odoo, portales y datos", "SYSPRO permanece como registro oficial; Odoo y los portales ordenan experiencia y procesos; la integración protege el núcleo.", page)
    layers = [
        ("EXPERIENCIA", "Portal Corporativo · portales · Odoo 19 · autoservicio de clientes y empleados", CYAN),
        ("PROCESOS", "SSO · roles · aprobaciones · handoffs · tareas · reuniones · auditoría", BLUE),
        ("DATOS E INTEGRACIÓN", "SYSPRO · Odoo · SQL Server · PostgreSQL · ODS · DW · APIs · eventos", GREEN),
        ("IA Y AUTOMATIZACIÓN", "ServerIA · modelos · agentes · RAG · motor determinista · alertas", VIOLET),
        ("NÚCLEO TRANSACCIONAL", "SYSPRO 6/7/8: finanzas, costos, inventario, productos, BOM y WIP", AMBER),
    ]
    for idx, (title, body, accent) in enumerate(layers):
        y = 1.48 + idx * 0.76
        rect(slide, 0.55, y, 7.28, 0.60, WHITE, LINE)
        rect(slide, 0.55, y, 0.09, 0.60, accent, accent, rounded=False)
        text(slide, 0.78, y + 0.13, 1.78, 0.30, title, 9.5, accent, True)
        text(slide, 2.60, y + 0.07, 5.00, 0.44, body, 9.0, INK, False, valign=MSO_ANCHOR.MIDDLE)
    add_rect = rect(slide, 8.05, 1.48, 4.72, 4.78, NAVY, NAVY)
    text(slide, 8.35, 1.72, 4.12, 0.35, "MIGRACIÓN SYSPRO 6 → 7 → 8", 11, WHITE, True, PP_ALIGN.CENTER)
    migration = [
        "Inventario AS-IS, bases, jobs y dependencias.",
        "Diseño de destino y matriz de compatibilidad.",
        "Dry-run, preflight y pruebas por proceso.",
        "Ventana de cutover, congelamiento y respaldo.",
        "Validación funcional y conciliación de datos.",
        "Rollback probado y evidencia de cierre.",
    ]
    bullets(slide, 8.32, 2.22, 4.12, 2.90, migration, 9.0, "D8E8FA", 5)
    pill(slide, 8.42, 5.36, 3.94, 0.38, "No migrar sin cutover y rollback auditables", "244F75", "FFD27A", 8.4)
    text(slide, 0.58, 5.50, 7.15, 0.62, "Principio: una fuente maestra, un dueño de dato y una traza común entre SYSPRO, Odoo, portales y DW.", 11, BLUE, True, PP_ALIGN.CENTER)
    notes(slide, "La migración SYSPRO 6–7–8 es un programa controlado por compuertas. No es un cambio de versión aislado: exige mapa de dependencias, pruebas, cutover, rollback y conciliación.")


def slide_05_odoo(prs, page):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    header(slide, "ODOO · EXPERIENCIA Y PROCESOS", "CRM, proyectos, encuestas y pedidos de clientes", "Odoo organiza la interacción y el trabajo; los portales exponen autoservicio y SYSPRO conserva el registro oficial.", page)
    cards = [
        ("ODOO / CRM", "• Leads, oportunidades y clientes.\n• Actividades y responsables.\n• Sincronización controlada a SYSPRO al aprobar crédito.", CYAN),
        ("PROYECTOS", "• Tareas, hitos, responsables, fechas y avance.\n• Proyectos operativos y de mejora.\n• Evidencia y seguimiento de cierre.", BLUE),
        ("ENCUESTAS", "• Satisfacción de clientes y empleados.\n• Evaluaciones y retroalimentación.\n• Resultados para decisiones y mejora continua.", GREEN),
        ("PEDIDOS DE CLIENTES", "• Catálogo, pedidos y estado en portal B2B.\n• Seguimiento de entrega y documentos.\n• Correlación pedido–producción–factura.", AMBER),
        ("ODOO 19 / PERSONAS", "• Seguridad industrial, salud y visitas.\n• Capacitación, desempeño y reclutamiento.\n• Integración con 7Time y nómina.", VIOLET),
        ("PORTALES Y AUTOSERVICIO", "• Cliente, proveedor y empleado.\n• Menos correo y digitación.\n• Estado visible y solicitudes trazables.", ROSE),
    ]
    for idx, (title, body, accent) in enumerate(cards):
        x = 0.55 + (idx % 3) * 4.16
        y = 1.48 + (idx // 3) * 2.48
        card(slide, x, y, 3.84, 2.10, title, body, accent, WHITE, 12.5, 9.4)
    notes(slide, "Odoo es la capa de experiencia y procesos para CRM, proyectos, encuestas, pedidos de cliente, personas y autoservicio. SYSPRO sigue siendo la verdad transaccional.")


def slide_06_portals(prs, page):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    header(slide, "PORTAFOLIO", "12 portales operando y 11 iniciativas en desarrollo", "Una sola puerta de entrada, SSO, rol, sesión, menú y retorno al Portal Corporativo.", page)
    portal = crop_portal()
    if portal:
        slide.shapes.add_picture(str(portal), Inches(0.55), Inches(1.46), width=Inches(7.20), height=Inches(4.68))
    else:
        card(slide, 0.55, 1.46, 7.20, 4.68, "Portal Corporativo", "Vista de portafolio y administración.", CYAN)
    card(
        slide,
        7.98,
        1.46,
        4.78,
        2.20,
        "Operando",
        "Comercial IA · Cotizador · Cost Driver · Manufactura · Compras · RRHH · Asistente RRHH · 7Time · Finanzas · Documentos SRI · Respaldos · eLearning.",
        GREEN,
        PALE_GREEN,
        13.0,
        9.0,
    )
    card(
        slide,
        7.98,
        3.84,
        4.78,
        2.30,
        "En construcción",
        "DevEngine 86% · ServerIA 78% · Eventos 75% · SRI 74% · SecurityIA 64% · Migración 61% · Crédito 58% · Calidad 46% · Control 41% · Planificación 38% · Programa 34%.",
        AMBER,
        PALE_AMBER,
        13.0,
        9.0,
    )
    notes(slide, "El Portal Corporativo es la puerta única. La homogeneidad visual y el SSO ya fueron auditados en 23 experiencias.")


def slide_07_customer_flow(prs, page):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    header(slide, "PROCESO COMERCIAL", "Del cliente al pedido, documento y cobro", "CRM, portal de clientes, crédito, escenarios, SYSPRO, SRI y cartera en una cadena trazable.", page)
    steps = [
        ("1", "CRM y cliente", "Lead, proyecto,\nencuesta y contacto", CYAN),
        ("2", "Pedido del cliente", "Portal B2B,\ncatálogo y estado", BLUE),
        ("3", "Crédito", "Riesgo, aging,\nclasificación A/B/C/D", GREEN),
        ("4", "Escenario y costo", "Cotizador, PT→MP,\nmargen y precio", AMBER),
        ("5", "SYSPRO", "Pedido, entrega,\nfactura y WIP", VIOLET),
        ("6", "SRI y cobranza", "XML/RIDE, alertas,\ncartera y caja", ROSE),
    ]
    for idx, (n, title, body, accent) in enumerate(steps):
        x = 0.48 + idx * 2.10
        rect(slide, x, 1.55, 1.78, 2.28, WHITE, LINE)
        rect(slide, x, 1.55, 1.78, 0.08, accent, accent, rounded=False)
        text(slide, x + 0.12, 1.72, 0.35, 0.30, n, 12, accent, True)
        text(slide, x + 0.12, 2.12, 1.54, 0.44, title, 10.8, INK, True)
        text(slide, x + 0.12, 2.70, 1.52, 0.75, body, 8.5, MUTED)
        if idx < 5:
            text(slide, x + 1.80, 2.25, 0.25, 0.35, "→", 15, CYAN, True)
    card(
        slide,
        0.55,
        4.15,
        6.02,
        2.30,
        "Controles del proceso",
        "• Precio y margen aprobados.\n• Crédito antes de comprometer producción.\n• Pedido correlacionado con entrega, factura y cobro.\n• Documento electrónico autorizado y archivado.\n• Promesa, acción y responsable de cobranza.",
        BLUE,
        WHITE,
        13,
        9.6,
    )
    card(
        slide,
        6.78,
        4.15,
        6.02,
        2.30,
        "Escenarios y decisiones",
        "• Cotizador con IA y Cost Driver para simular materiales, operaciones, tarifas y margen.\n• Simulador PT→MP y presupuesto comercial.\n• Escenarios sin tocar datos oficiales.\n• KPI: conversión, margen, OTIF, DSO y caja.",
        AMBER,
        PALE_AMBER,
        13,
        9.6,
    )
    notes(slide, "El cliente inicia y consulta desde CRM y portal; la empresa responde con crédito, costo/escenario, pedido SYSPRO, factura electrónica y cobranza.")


def slide_08_production(prs, page):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    header(slide, "PLANIFICACIÓN Y CONTROL", "Plan semanal auditable, carga al ERP y control de piso", "Pedidos y capacidad se convierten en un plan aprobado; la ejecución se reporta desde piso y se carga en SYSPRO.", page)
    steps = [
        ("Pedidos y capacidad", "BackOrder, materiales, horas y restricciones", CYAN),
        ("Escenarios", "Simular prioridades, turnos y capacidad", BLUE),
        ("Reunión semanal", "Aprobar, congelar y publicar plan", GREEN),
        ("Cargar en SYSPRO", "Plan aprobado, Jobs y secuencia", AMBER),
        ("Control de piso", "Operador: cantidad, tiempo, paro, scrap", VIOLET),
        ("WIP y transferencias", "Consumo, terminados y bodegas", ROSE),
    ]
    for idx, (title, body, accent) in enumerate(steps):
        x = 0.45 + idx * 2.11
        rect(slide, x, 1.50, 1.78, 1.92, WHITE, LINE)
        rect(slide, x, 1.50, 1.78, 0.08, accent, accent, rounded=False)
        text(slide, x + 0.12, 1.72, 1.52, 0.48, title, 10.4, INK, True, PP_ALIGN.CENTER)
        text(slide, x + 0.12, 2.28, 1.52, 0.72, body, 8.3, MUTED, False, PP_ALIGN.CENTER)
        if idx < 5:
            text(slide, x + 1.80, 2.14, 0.25, 0.32, "→", 14, CYAN, True)
    card(
        slide,
        0.55,
        3.75,
        4.00,
        2.62,
        "Planificación",
        "• Plan semanal según pedidos y capacidad.\n• Aprobación, versión congelada y responsables.\n• Seguimiento diario, atrasos, desfases y reemplazos.\n• Cierre de cumplimiento y desempeño.\n• Avance del módulo: 38%.",
        AMBER,
        PALE_AMBER,
        13,
        9.5,
    )
    card(
        slide,
        4.74,
        3.75,
        4.00,
        2.62,
        "Control de piso y ERP",
        "• Informe del operador desde estación/tablet.\n• Validación de cantidad, lote, tiempo, paro y scrap.\n• Carga de avance y consumo en SYSPRO.\n• Transferencias entre bodegas con bitácora.\n• Avance del módulo: 41%.",
        VIOLET,
        WHITE,
        13,
        9.5,
    )
    card(
        slide,
        8.93,
        3.75,
        3.87,
        2.62,
        "Calidad y cierre",
        "• Inspección, PNC, disposición y evidencia.\n• Rechazo/retrabajo y cuarentena.\n• Alertas por incumplimiento.\n• OEE, OTIF, scrap, adherencia y causas.\n• Avance del módulo: 46%.",
        GREEN,
        PALE_GREEN,
        13,
        9.5,
    )
    notes(slide, "El circuito objetivo es: pedidos y capacidad → escenarios → reunión de aprobación → cargar plan en SYSPRO → reporte del operador → transferencias WIP → calidad/PNC → cierre semanal auditable.")


def slide_09_industry40(prs, page):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    header(slide, "INDUSTRIA 4.0", "Sensores, integrador y datos de máquina", "No comprar sensores aislados: contratar un integrador que entregue datos confiables, integración y soporte dentro de la arquitectura.", page)
    components = [
        ("MÁQUINA PILOTO", "Sensores de estado, conteo, tiempo, paro y scrap.", CYAN),
        ("CONECTIVIDAD", "PLC/OPC-UA, gateway industrial, red segmentada y hora confiable.", BLUE),
        ("INTEGRADOR", "Ingeniería, instalación, calibración, pruebas, capacitación y soporte.", AMBER),
        ("PLATAFORMA", "Eventos → validación → OEE/scrap → portal y alertas → evidencia.", GREEN),
    ]
    for idx, (title, body, accent) in enumerate(components):
        x = 0.55 + idx * 3.12
        card(slide, x, 1.50, 2.82, 1.54, title, body, accent, WHITE, 11.4, 9.0)
    rows = [
        ["Entregable del integrador", "Criterio de aceptación"],
        ["Arquitectura y lista de materiales", "Sensores, PLC, gateway, red, licencias y repuestos definidos"],
        ["Instalación y puesta en marcha", "Máquina piloto operando y datos disponibles en plataforma"],
        ["Modelo de datos", "Máquina, orden, operación, producto, turno, evento y tiempo"],
        ["Integración y ciberseguridad", "Acceso segmentado, mínimos permisos, logs y soporte"],
        ["Pruebas y capacitación", "Precisión, disponibilidad, Manual, SOP y transferencia al equipo"],
    ]
    table(slide, 0.55, 3.36, 8.00, 2.82, rows, [2.25, 3.40], 8.5)
    card(
        slide,
        8.78,
        3.36,
        4.02,
        2.82,
        "Valor esperado",
        "• Medir carga, tiempos, paradas y scrap sin digitación.\n• Explicar OEE, costo y desviaciones.\n• Detectar anomalías y activar mantenimiento/calidad.\n• Alimentar SYSPRO, DW, Cost Driver y portales.\n• Escalar sólo después de validar el piloto.",
        VIOLET,
        WHITE,
        13,
        9.4,
    )
    notes(slide, "La inversión en Industria 4.0 debe evaluarse como un paquete integrado: sensores + conectividad + integrador + modelo de datos + ciberseguridad + soporte + adopción.")


def slide_10_investment(prs, page):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    header(slide, "INVERSIÓN Y TCO", "Distribución propuesta de la inversión", "Los porcentajes guían prioridades; los montos deben validarse con cotizaciones, alcance y línea base.", page)
    allocations = [
        ("35%", "IA local, datos e infraestructura", "Servidores/NVMe, gateway, bases, respaldo, conectividad y observabilidad.", CYAN),
        ("25%", "Automatización, agentes y sensores", "Integrador Industria 4.0, sensores, PLC/gateway, agentes y flujos.", AMBER),
        ("25%", "Capacitación y gestión del cambio", "Talleres por rol, campeones, ayuda contextual, acompañamiento y adopción.", GREEN),
        ("15%", "Gobierno, seguridad y auditoría", "Identidad, permisos, políticas, evaluación, pruebas y control interno.", VIOLET),
    ]
    for idx, (pct, title, body, accent) in enumerate(allocations):
        x = 0.55 + (idx % 2) * 6.22
        y = 1.48 + (idx // 2) * 2.03
        rect(slide, x, y, 5.92, 1.70, WHITE, LINE)
        rect(slide, x, y, 0.09, 1.70, accent, accent, rounded=False)
        text(slide, x + 0.24, y + 0.18, 1.10, 0.48, pct, 23, accent, True)
        text(slide, x + 1.47, y + 0.20, 4.05, 0.40, title, 12.3, INK, True)
        text(slide, x + 1.47, y + 0.72, 4.05, 0.68, body, 9.4, MUTED)
    rows = [
        ["Decisión de inversión", "Criterio"],
        ["Invertir por etapas", "Piloto → evidencia → escala; no financiar todo el alcance al inicio"],
        ["TCO", "Hardware, licencias, integrador, soporte, nube/API, seguridad y capacitación"],
        ["Valor", "Eficiencia, capital liberado, riesgo evitado, calidad y velocidad"],
    ]
    table(slide, 0.55, 5.62, 12.20, 1.05, rows, [2.10, 7.00], 8.5)
    notes(slide, "No se presentan montos sin cotización. La propuesta es una distribución indicativa de inversión y un criterio de compra: piloto, evidencia, escala. El integrador debe cotizar por entregables verificables.")


def slide_11_controls_audit(prs, page):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    header(slide, "CONTROLES Y AUDITORÍAS", "Control interno, seguridad y reuniones de seguimiento", "Los controles deben operar en el proceso y dejar evidencia para gerencia, auditoría interna y revisión externa.", page)
    cards = [
        ("Identidad y acceso", "SSO, roles, segregación, recertificación, sesiones y auditoría.", CYAN),
        ("Trazabilidad", "Actor, fecha, dato, documento, ejecución, evidencia y resultado.", BLUE),
        ("SecurityIA", "36 reglas, 20 capacidades, Entra/Graph/Exchange en solo lectura; cerrar piloto.", VIOLET),
        ("Calidad y cambios", "DevEngine, QA independiente, pruebas, Architecture Validator y rollback.", GREEN),
        ("Continuidad", "Respaldos, restauración, salud de bases, logs y recuperación.", AMBER),
        ("Cumplimiento", "Documentos SRI, accesos, XML/RIDE, retención y auditoría.", ROSE),
    ]
    for idx, (title, body, accent) in enumerate(cards):
        x = 0.55 + (idx % 3) * 4.14
        y = 1.46 + (idx // 3) * 1.25
        rect(slide, x, y, 3.82, 1.04, WHITE, LINE)
        rect(slide, x, y, 0.08, 1.04, accent, accent, rounded=False)
        text(slide, x + 0.18, y + 0.14, 3.45, 0.30, title, 10.8, accent, True)
        text(slide, x + 0.18, y + 0.50, 3.45, 0.45, body, 8.6, MUTED)
    rect(slide, 0.55, 4.32, 12.20, 2.05, NAVY, NAVY)
    text(slide, 0.80, 4.53, 3.25, 0.35, "RITMO DE REUNIONES", 12, WHITE, True)
    cadence = [
        ("SEMANAL", "Plan semanal, capacidad, atrasos, reemplazos y cierre de cumplimiento."),
        ("QUINCENAL", "Comité de portafolio: riesgos, controles, decisiones, deuda y KPI."),
        ("MENSUAL", "Revisión gerencial de valor, cartera, costos, auditoría y adopción."),
        ("TRIMESTRAL", "Auditoría interna de accesos, evidencias, proveedores, IA y continuidad."),
    ]
    for idx, (period, body) in enumerate(cadence):
        x = 0.78 + idx * 2.98
        pill(slide, x, 5.00, 2.60, 0.30, period, "244F75", "FFD27A", 8.0)
        text(slide, x, 5.42, 2.60, 0.72, body, 8.6, "D8E8FA")
    notes(slide, "Las reuniones deben tener salidas: plan aprobado, acta, decisiones, riesgos, responsables y fecha. La auditoría no es una reunión anual: es seguimiento continuo con evidencia.")


def slide_12_kpis(prs, page):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    header(slide, "KPI Y RETORNO", "Indicadores para demostrar valor", "Métricas simples, comparables y con línea base antes de cada piloto.", page)
    groups = [
        ("OPERACIÓN", ["OEE +10–20%", "Scrap −30–50%", "OTIF > 95%", "Adherencia al plan semanal", "Tiempo de recuperación de respaldo"], CYAN),
        ("COMERCIAL Y FINANZAS", ["Conversión y ciclo lead→pedido", "Margen y contribución", "DSO y mora", "Caja proyectada ±5–10%", "Inventario inmovilizado"], GREEN),
        ("CONTROL", ["Cobertura SSO y permisos recertificados", "Hallazgos críticos cerrados", "Trazabilidad por transacción", "Excepciones con responsable", "Pruebas y gates aprobados"], VIOLET),
        ("PERSONAS E IA", ["Adopción por rol", "Uso de autoservicio", "Capacitación completada", "Respuesta con evidencia", "Latencia, costo y aceptación"], AMBER),
    ]
    for idx, (title, items, accent) in enumerate(groups):
        x = 0.55 + (idx % 2) * 6.22
        y = 1.48 + (idx // 2) * 2.48
        rect(slide, x, y, 5.92, 2.12, WHITE, LINE)
        rect(slide, x, y, 5.92, 0.08, accent, accent, rounded=False)
        text(slide, x + 0.20, y + 0.22, 5.35, 0.32, title, 11.5, accent, True)
        bullets(slide, x + 0.20, y + 0.68, 5.35, 1.26, items, 9.2, MUTED, 3)
    text(slide, 0.58, 6.60, 12.0, 0.28, "Regla: ningún piloto se escala sin línea base, resultado, costo, riesgo y responsable.", 10.3, BLUE, True, PP_ALIGN.CENTER)
    notes(slide, "Los KPI del plan original sirven como metas a validar. El programa debe medir operación, finanzas, control, personas e IA.")


def slide_13_90_days(prs, page):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    header(slide, "PRIMEROS 90 DÍAS", "Plan de arranque y decisiones", "Tres tramos para ordenar, cerrar procesos núcleo y auditar antes de escalar.", page)
    stages = [
        (
            "DÍAS 1–30",
            "Ordenar",
            ["Sponsor, dueños de proceso y datos.", "Backlog único y matriz RACI.", "Limpiar entornos y cerrar 112/112 DevEngine.", "Resolver piloto SecurityIA.", "Política IA/datos y accesos."],
            CYAN,
        ),
        (
            "DÍAS 31–60",
            "Construir y controlar",
            ["Piloto de plan semanal auditable.", "Control de piso + carga SYSPRO.", "PNC/calidad y transferencias.", "Cierre de crédito y cobranza.", "Matriz de controles internos."],
            BLUE,
        ),
        (
            "DÍAS 61–90",
            "Auditar y decidir",
            ["Primera auditoría real SecurityIA.", "Revisión de accesos y segregación.", "Evaluación de pilotos vs. línea base.", "Cotización de integrador Industria 4.0.", "Decidir escalar, ajustar o detener."],
            GREEN,
        ),
    ]
    for idx, (period, title, items, accent) in enumerate(stages):
        x = 0.55 + idx * 4.16
        rect(slide, x, 1.46, 3.84, 3.72, WHITE, LINE)
        pill(slide, x + 0.18, 1.66, 1.18, 0.30, period, accent, WHITE, 8.2)
        text(slide, x + 0.18, 2.12, 3.45, 0.38, title, 13.5, INK, True)
        bullets(slide, x + 0.18, 2.68, 3.45, 2.20, items, 9.2, MUTED, 5)
    rect(slide, 0.55, 5.52, 12.20, 0.88, NAVY, NAVY)
    text(slide, 0.82, 5.73, 11.66, 0.34, "DECISIONES: aprobar gobierno y responsables · política IA/datos · plan anual · pilotos · contratación de integrador y presupuesto por etapas.", 10.0, WHITE, True, PP_ALIGN.CENTER, MSO_ANCHOR.MIDDLE)
    text(slide, 0.58, 6.62, 12.0, 0.26, "Criterio de cierre: cada proceso debe tener dueño, regla, control, indicador, evidencia y decisión de valor.", 10.2, BLUE, True, PP_ALIGN.CENTER)
    notes(slide, "Los primeros 90 días deben dar orden y evidencia. La contratación del integrador Industria 4.0 debe iniciar con arquitectura y alcance, no sólo cotización de sensores.")


def build():
    prs = Presentation()
    prs.slide_width = Inches(W)
    prs.slide_height = Inches(H)
    prs.core_properties.title = "Accesos Digitales · Resumen Gerencial"
    prs.core_properties.subject = "Transformación digital, procesos, inversión, Industria 4.0, SYSPRO 6-7-8, Odoo, portales, control y auditoría"
    prs.core_properties.author = "Plastiempaques S.A. · Accesos Digitales"
    prs.core_properties.keywords = "Accesos Digitales, gerencia, SYSPRO, Odoo, Industria 4.0, sensores, auditoría"

    slide_01_cover(prs)
    slide_02_summary(prs, 2)
    slide_03_origin(prs, 3)
    slide_04_architecture(prs, 4)
    slide_05_odoo(prs, 5)
    slide_06_portals(prs, 6)
    slide_07_customer_flow(prs, 7)
    slide_08_production(prs, 8)
    slide_09_industry40(prs, 9)
    slide_10_investment(prs, 10)
    slide_11_controls_audit(prs, 11)
    slide_12_kpis(prs, 12)
    slide_13_90_days(prs, 13)

    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    prs.save(OUTPUT)
    return OUTPUT


if __name__ == "__main__":
    print(build())
