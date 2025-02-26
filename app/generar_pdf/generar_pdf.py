import json
from reportlab.lib.pagesizes import letter
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from io import BytesIO
from app.company.db_empresa import DBEmpresa
from io import BytesIO
from reportlab.lib.pagesizes import letter
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak
from reportlab.lib.enums import TA_CENTER, TA_RIGHT
from reportlab.lib.pagesizes import letter
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, Image, PageBreak
from reportlab.lib.enums import TA_CENTER, TA_RIGHT, TA_LEFT
from reportlab.lib.units import inch, cm
from io import BytesIO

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
    Genera un PDF de factura con un diseño profesional simplificado.
    
    :param data: Diccionario con los datos de la factura (empresa, cliente, venta, detalles).
    :return: Un objeto BytesIO con el PDF generado.
    """
    buffer = BytesIO()
    # Usar tamaño A4 para factura peruana
    doc = SimpleDocTemplate(buffer, pagesize=letter, rightMargin=1*cm, leftMargin=1*cm, topMargin=1*cm, bottomMargin=1*cm)
    styles = getSampleStyleSheet()

    # Estilos personalizados
    style_title = ParagraphStyle(
        name='Title',
        parent=styles['Heading1'],
        fontSize=16,
        leading=18,
        alignment=TA_CENTER,
        spaceAfter=6
    )
    style_subtitle = ParagraphStyle(
        name='Subtitle',
        parent=styles['Heading2'],
        fontSize=14,
        leading=16,
        alignment=TA_CENTER,
        spaceAfter=6
    )
    style_header = ParagraphStyle(
        name='Header',
        parent=styles['Normal'],
        fontSize=9,
        leading=11,
        alignment=TA_LEFT,
        spaceAfter=2
    )
    style_right = ParagraphStyle(
        name='Right',
        parent=styles['Normal'],
        fontSize=9,
        leading=11,
        alignment=TA_RIGHT,
        spaceAfter=2
    )
    style_center = ParagraphStyle(
        name='Center',
        parent=styles['Normal'],
        fontSize=9,
        leading=11,
        alignment=TA_CENTER,
        spaceAfter=2
    )
    style_total = ParagraphStyle(
        name='Total',
        parent=styles['Normal'],
        fontSize=10,
        leading=12,
        alignment=TA_RIGHT,
        fontName='Helvetica-Bold'
    )

    elements = []

    # Cabecera con datos de la empresa
    elements.append(Paragraph(f"<b>{data['empresa']['nombre']}</b>", style_title))
    elements.append(Paragraph("<b>BOLETA DE VENTA ELECTRÓNICA</b>", style_subtitle))
    elements.append(Paragraph(f"<b>Nº {data['venta']['numero_comprobante']}</b>", style_subtitle))
    
    # Dirección y RUC
    elements.append(Paragraph(f"Dirección: {data['empresa']['direccion']}", style_center))
    elements.append(Paragraph(f"R.U.C.: {data['empresa']['ruc']}", style_center))
    
    elements.append(Spacer(1, 20))
    
    # Línea divisoria gris
    grey_line = Table([[""]], colWidths=[doc.width], rowHeights=[1])
    grey_line.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, -1), colors.lightgrey),
    ]))
    elements.append(grey_line)
    
    # Datos del cliente y fechas
    elements.append(Spacer(1, 10))
    
    cliente_data = [
        [Paragraph("<b>NOMBRE CLIENTE:</b>", style_header), 
         Paragraph(data["cliente"]["nombre"], style_header),
         Paragraph("<b>FECHA:</b>", style_header),
         Paragraph(data["venta"]["fecha_venta"], style_header)],
        [Paragraph("<b>DNI:</b>", style_header), 
         Paragraph(data["cliente"]["dni"], style_header),
         Paragraph("", style_header),
         Paragraph("", style_header)]
    ]
    
    cliente_table = Table(cliente_data, colWidths=[doc.width/6.0, doc.width/3.0, doc.width/6.0, doc.width/3.0])
    cliente_table.setStyle(TableStyle([
        ('VALIGN', (0, 0), (-1, -1), 'TOP'),
    ]))
    elements.append(cliente_table)
    
    elements.append(Spacer(1, 20))
    
    # Tabla de productos simplificada
    detalles = data.get("detalles", [])
    headers = ["ITEM", "DESCRIPCIÓN", "CANT.", "PRECIO UNIT", "VALOR DE VENTA", "IMPORTE TOTAL"]
    
    # Calcula ancho para cada columna
    col_widths = [
        doc.width*0.07,  # ITEM
        doc.width*0.43,  # DESCRIPCIÓN
        doc.width*0.1,   # CANT.
        doc.width*0.1,   # PRECIO UNIT
        doc.width*0.15,  # VALOR DE VENTA
        doc.width*0.15   # IMPORTE TOTAL
    ]
    
    productos_data = [headers]
    
    for i, detalle in enumerate(detalles, 1):
        precio = float(detalle.get("precio_unitario", 0))
        cantidad = int(detalle.get("cantidad", 0))
        subtotal = float(detalle.get("subtotal", 0))
        valor_venta = subtotal/1.18  # Valor sin IGV
        
        productos_data.append([
            str(i),                              # ITEM
            detalle.get("producto", "N/A"),      # DESCRIPCIÓN
            str(cantidad),                       # CANT.
            f"{precio:.2f}",                     # PRECIO UNIT
            f"{valor_venta:.2f}",                # VALOR DE VENTA
            f"{subtotal:.2f}"                    # IMPORTE TOTAL
        ])
    
    productos_table = Table(productos_data, colWidths=col_widths)
    productos_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.lightgrey),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.black),
        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
        ('ALIGN', (1, 1), (1, -1), 'LEFT'),    
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, 0), 9),
        ('FONTSIZE', (0, 1), (-1, -1), 9),
        ('BOTTOMPADDING', (0, 0), (-1, 0), 6),
        ('TOPPADDING', (0, 0), (-1, 0), 6),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
    ]))
    elements.append(productos_table)
    
    # Espacio para totales
    elements.append(Spacer(1, 15))
    
    # Tabla para totales simplificados
    monto_total = float(data["venta"]["monto_total"])
    subtotal = monto_total/1.18
    igv = monto_total - subtotal
    
    totales = [
        ["", Paragraph("<b>SUBTOTAL:</b>", style_right), Paragraph(f"S/. {subtotal:.2f}", style_right)],
        ["", Paragraph("<b>IGV (18%):</b>", style_right), Paragraph(f"S/. {igv:.2f}", style_right)],
        ["", Paragraph("<b>TOTAL:</b>", style_total), Paragraph(f"S/. {monto_total:.2f}", style_total)]
    ]
    
    totales_table = Table(totales, colWidths=[doc.width*0.7, doc.width*0.15, doc.width*0.15])
    totales_table.setStyle(TableStyle([
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ('ALIGN', (-2, -1), (-1, -1), 'RIGHT'),
        ('LINEABOVE', (-2, -1), (-1, -1), 1, colors.black),
    ]))
    elements.append(totales_table)
    
    # Construir el PDF
    doc.build(elements)
    
    # Retornar el PDF como un objeto BytesIO
    buffer.seek(0)
    return buffer