import json
from reportlab.lib.pagesizes import letter
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from io import BytesIO
from app.company.db_empresa import DBEmpresa

def safe_value(value):
    """Retorna 'N/A' si el valor es None o vacío."""
    return value if value not in [None, "", "null"] else "N/A"

def consultar_venta_por_id(numero_comprobante, id_empresa):
    """
    Consulta la base de datos para obtener los detalles de una venta y devuelve un JSON con la información formateada.

    :param numero_comprobante: Número de comprobante de la venta.
    :param id_empresa: ID de la empresa a la que pertenece la venta.
    :return: JSON con la información de la venta.
    """
    empresa = DBEmpresa(id_empresa)

    # Datos de la empresa
    empresa_data = {
        "ruc": safe_value(empresa.get_ruc()),
        "nombre": safe_value(empresa.get_nombre()),
        "direccion": safe_value(empresa.get_direccion()),
        "telefono": safe_value(empresa.get_telefono()),
        "email": safe_value(empresa.get_email())
    }

    # Obtener venta
    comprobante = empresa.get_ventas(comprobante=numero_comprobante)
    if not comprobante or "ventas" not in comprobante or not comprobante["ventas"]:
        return json.dumps({"error": "No se encontró la venta"}, indent=4)

    venta = comprobante["ventas"][0]

    # Obtener cliente
    cliente_id = venta["cliente_id"]
    cliente = empresa.get_cliente_por_id(cliente_id)["cliente"]

    # Obtener detalles de la venta
    detalles = empresa.get_VistaDetallesVentas(venta["venta_id"])["detalles_venta"]

    # Crear estructura simplificada para la factura
    factura = {
        "empresa": empresa_data,
        "cliente": {
            "nombre": safe_value(cliente.get("nombre")),
            "dni": safe_value(cliente.get("dni")),
            "tipo_cliente": safe_value(cliente.get("tipo_cliente")),
            "ultima_compra": safe_value(str(cliente.get("ultima_compra")))
        },
        "venta": {
            "fecha_venta": safe_value(str(venta.get("fecha_venta"))),
            "numero_comprobante": safe_value(venta.get("numero_comprobante")),
            "monto_total": safe_value(venta.get("monto_total")),
            "cantidad_total_unidades": safe_value(venta.get("cantidad_total_unidades"))
        },
        "detalles": [
            {
                "producto": safe_value(detalle.get("nombre_producto")),
                "cantidad": safe_value(detalle.get("cantidad_producto")),
                "precio_unitario": safe_value(detalle.get("precio_venta")),
                "subtotal": safe_value(detalle.get("cantidad_producto") * detalle.get("precio_venta"))
            }
            for detalle in detalles
        ]
    }

    return json.dumps(factura, indent=4)

def generar_factura_pdf(data):
    """
    Genera un PDF de factura a partir de los datos proporcionados en formato JSON.
    
    :param data: Diccionario con los datos de la factura (empresa, cliente, venta, detalles).
    :return: Un objeto BytesIO con el PDF generado.
    """
    buffer = BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=letter)
    styles = getSampleStyleSheet()
    elements = []

    # Datos de la empresa
    empresa = data.get("empresa", {})
    empresa_info = [
        Paragraph(f"<b>RUC:</b> {empresa.get('ruc', 'N/A')}", styles["Normal"]),
        Paragraph(f"<b>Nombre:</b> {empresa.get('nombre', 'N/A')}", styles["Normal"]),
        Paragraph(f"<b>Dirección:</b> {empresa.get('direccion', 'N/A')}", styles["Normal"]),
        Paragraph(f"<b>Teléfono:</b> {empresa.get('telefono', 'N/A')}", styles["Normal"]),
        Paragraph(f"<b>Email:</b> {empresa.get('email', 'N/A')}", styles["Normal"]),
    ]
    elements.extend(empresa_info)
    elements.append(Spacer(1, 12))

    # Datos del cliente
    cliente = data.get("cliente", {})
    cliente_info = [
        Paragraph("<b>Cliente:</b>", styles["Heading3"]),
        Paragraph(f"<b>Nombre:</b> {cliente.get('nombre', 'N/A')}", styles["Normal"]),
        Paragraph(f"<b>DNI:</b> {cliente.get('dni', 'N/A')}", styles["Normal"]),
        Paragraph(f"<b>Tipo de Cliente:</b> {cliente.get('tipo_cliente', 'N/A')}", styles["Normal"]),
        Paragraph(f"<b>Última Compra:</b> {cliente.get('ultima_compra', 'N/A')}", styles["Normal"]),
    ]
    elements.extend(cliente_info)
    elements.append(Spacer(1, 12))

    # Datos de la venta
    venta = data.get("venta", {})
    venta_info = [
        Paragraph("<b>Venta:</b>", styles["Heading3"]),
        Paragraph(f"<b>Fecha:</b> {venta.get('fecha_venta', 'N/A')}", styles["Normal"]),
        Paragraph(f"<b>Número de Comprobante:</b> {venta.get('numero_comprobante', 'N/A')}", styles["Normal"]),
        Paragraph(f"<b>Monto Total:</b> {venta.get('monto_total', 'N/A')}", styles["Normal"]),
        Paragraph(f"<b>Cantidad Total de Unidades:</b> {venta.get('cantidad_total_unidades', 'N/A')}", styles["Normal"]),
    ]
    elements.extend(venta_info)
    elements.append(Spacer(1, 12))

    # Detalles de la venta
    detalles = data.get("detalles", [])
    if detalles:
        elements.append(Paragraph("<b>Detalles de la Venta:</b>", styles["Heading3"]))
        encabezados = ["Producto", "Cantidad", "Precio Unitario", "Subtotal"]
        datos_tabla = [encabezados] + [
            [
                detalle.get("producto", "N/A"),
                str(detalle.get("cantidad", "N/A")),
                str(detalle.get("precio_unitario", "N/A")),
                str(detalle.get("subtotal", "N/A"))
            ]
            for detalle in detalles
        ]
        tabla = Table(datos_tabla)
        tabla.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
            ('GRID', (0, 0), (-1, -1), 1, colors.black),
        ]))
        elements.append(tabla)

    # Construir el PDF
    doc.build(elements)

    # Retornar el PDF como un objeto BytesIO
    buffer.seek(0)
    return buffer