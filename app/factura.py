from fpdf import FPDF
import json

# Función para generar el PDF
def generar_cotizacion(data):
    # Clase personalizada para generar el PDF
    class PDF(FPDF):
        def header(self):
            # Título principal
            self.set_font('Arial', 'B', 14)
            self.cell(0, 10, data["empresa_contacto"]["nombre"], ln=True, align='C')
            self.set_font('Arial', '', 10)
            self.cell(0, 10, f"RUC: {data['empresa_contacto']['ruc']}", ln=True, align='C')
            self.ln(10)

        def footer(self):
            # Posicionar la línea decorativa para la firma
            self.set_y(-33)  # Subimos la posición a 50 píxeles desde abajo
            self.set_draw_color(0, 0, 0)  # Negro
            self.set_line_width(0.5)
            self.line(70, self.get_y(), 140, self.get_y())  # Línea corta y centrada para la firma

            # Datos de contacto en la parte inferior
            self.set_y(-30)  # Ajusta para que siempre esté en la parte inferior
            self.set_font('Arial', 'B', 8)
            contacto = data["empresa_contacto"]
            self.multi_cell(0, 5, 
                            f"{contacto['nombre']}\n"
                            f"{contacto['direccion']}\n"
                            f"Teléfono: {contacto['telefono']}\n"
                            f"Correo: {contacto['correo']}",
                            align='C')

    # Crear el documento PDF
    pdf = PDF()
    pdf.add_page()

    # Datos principales en dos columnas
    pdf.set_font("Arial", size=10)
    pdf.cell(90, 10, f"Empresa: {data['empresa']}", border=0)
    pdf.cell(0, 10, f"Vehículo: {data['vehiculo']}", border=0, ln=True)
    pdf.cell(90, 10, f"RUC: {data['ruc']}", border=0)
    pdf.cell(0, 10, f"Placa: {data['placa']}", border=0, ln=True)
    pdf.ln(5)

    # Mensaje inicial
    pdf.set_font("Arial", size=10)
    pdf.multi_cell(0, 10, "Para nosotros es un gusto saludarle y, mediante la presente, dar respuesta a la solicitud de cotización que hemos recibido. A continuación, le proporcionamos la información que nos ha solicitado.\n")
    pdf.ln(5)

    # Título de la cotización
    pdf.set_font("Arial", "B", 12)
    pdf.cell(0, 10, f"Cotización: {data['cotizacion_numero']}", border=0, align='C', ln=True)
    pdf.ln(2)

    # Tabla de productos
    pdf.set_font("Arial", "B", 10)
    pdf.set_fill_color(230, 230, 230)
    colum_size = 8
    pdf.cell(10, colum_size, "Ítem", border=1, align='C', fill=True)
    pdf.cell(80, colum_size, "Descripción", border=1, align='C', fill=True)
    pdf.cell(20, colum_size, "Cantidad", border=1, align='C', fill=True)
    pdf.cell(40, colum_size, "Precio Unitario", border=1, align='C', fill=True)
    pdf.cell(40, colum_size, "Costo Total", border=1, align='C', fill=True)
    pdf.ln()

    pdf.set_font("Arial", size=10)
    subtotal = 0
    for index, producto in enumerate(data["productos"], start=1):
        descripcion = producto["descripcion"]
        cantidad = producto["cantidad"]
        precio_unitario = producto["precioUnitario"]
        costo_total = cantidad * precio_unitario
        subtotal += costo_total

        pdf.cell(10, colum_size, str(index), border=1, align='C')
        pdf.cell(80, colum_size, descripcion, border=1)
        pdf.cell(20, colum_size, str(cantidad), border=1, align='C')
        pdf.cell(40, colum_size, f"S/ {precio_unitario:.2f}", border=1, align='C')
        pdf.cell(40, colum_size, f"S/ {costo_total:.2f}", border=1, align='C')
        pdf.ln()

    # Totales
    igv = subtotal * 0.18
    total = subtotal + igv

    pdf.set_font("Arial", "B", 10)
    pdf.cell(150, 10, "Subtotal:", border=0, align='R')
    pdf.cell(40, 10, f"S/ {subtotal:.2f}", border=1, align='C')
    pdf.ln()
    pdf.cell(150, 10, "IGV (18%):", border=0, align='R')
    pdf.cell(40, 10, f"S/ {igv:.2f}", border=1, align='C')
    pdf.ln()
    pdf.cell(150, 10, "Total:", border=0, align='R')
    pdf.cell(40, 10, f"S/ {total:.2f}", border=1, align='C')
    pdf.ln(12)

    # Mensaje final
    pdf.set_font("Arial", size=10)
    pdf.multi_cell(0, 10, "Sin nada más que agregar, queremos expresarle nuestro agradecimiento por interesarse en nuestros productos y servicios.\nAtentamente,")
    pdf.ln(10)

    # Guardar el archivo PDF
    pdf.output("cotizacion.pdf")
    print("Cotización generada exitosamente como 'cotizacion.pdf'.")

# Llamada a la función con los datos
# Datos de ejemplo en formato JSON
data = {
    "empresa": "CONFIPETROL",
    "vehiculo": "JAC",
    "ruc": "20357259976",
    "placa": "BWH-555",
    "cotizacion_numero": "001-2025",
    "productos": [
        {"descripcion": "Aceite de motor", "cantidad": 2, "precioUnitario": 150.00},
        {"descripcion": "Filtro de aire", "cantidad": 1, "precioUnitario": 75.00},
        {"descripcion": "Revisión general", "cantidad": 1, "precioUnitario": 50.00}
    ],
    "empresa_contacto": {
        "nombre": "TRANSPORTES Y SERVICIOS LUCIA FRANES E.I.R.L",
        "ruc": "20609738791",
        "direccion": "A.H. VICENTE CHUNGA ALDANA MZ.A-LOTE01 SECHURA",
        "telefono": "959671912",
        "correo": "Transporte.luciafranes@gmail.com"
    }
}
generar_cotizacion(data)