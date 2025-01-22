from flask import render_template
import pdfkit

def generate_invoice(data):
    """Genera una factura en formato PDF a partir de los datos proporcionados."""
    rendered = render_template('factura.html', data=data)
    pdf = pdfkit.from_string(rendered, False)
    return pdf