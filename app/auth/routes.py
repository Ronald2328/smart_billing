from datetime import datetime, timedelta
from flask import jsonify, render_template, request, redirect, url_for, abort, session, send_file
from functools import wraps
from app import app
from app.company.db_empresa import DBEmpresa
from app.company.db_main import DBMain
from app.chatbot.chatbot import ChatProcessor
from app.generar_pdf.generar_pdf import consultar_venta_por_id, generar_factura_pdf
import json

app.secret_key = 'novadatapiura2025'

def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'username' not in session:
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated_function

@app.route('/')
def index():
    if 'username' in session:
        return redirect(url_for('dashboard'))
    return redirect(url_for('login'))

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')

        db = DBMain()
        try:
            if db.authenticate_user(username, password):
                return redirect(url_for('dashboard'))
        finally:
            db.close()
            
    return render_template('login.html')

@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('login'))

@app.route('/dashboard')
@login_required
def dashboard():
    id_empresa = session.get('id_empresa')
    empresa_db = DBEmpresa(id_empresa)
    
    data1 = empresa_db.get_ventas()
    data2 = empresa_db.get_clientes()
    data3 = empresa_db.get_productos()
    data4 = empresa_db.get_distribucion_clientes() 
    metrica = empresa_db.get_dashboard_data()

    return render_template('dashboard.html', 
                         username=session['username'],
                         data1=data1,
                         data2=data2,
                         data3=data3,
                         data4=data4,
                         metrica=metrica,
                         active_page='dashboard')


@app.route('/productos')
@login_required
def productos():
    id_empresa = session.get('id_empresa')
    empresa_db = DBEmpresa(id_empresa)
    data = empresa_db.get_productos()

    return render_template('productos.html', 
                         username=session['username'],
                         data=data,
                         active_page='productos')

# Ruta para agregar un nuevo producto
@app.route('/producto/agregar', methods=['POST'])
@login_required
def agregar_producto():
    try:
        id_empresa = session.get('id_empresa')
        empresa_db = DBEmpresa(id_empresa)
        
        datos = request.json
        producto = {
            'nombre_producto': datos['nombre_producto'],
            'precio_compra': datos['precio_compra'],
            'precio_venta': datos['precio_venta'],
            'unidades_disponibles': datos['unidades_disponibles']
        }
        
        resultado = empresa_db.insertar_producto(producto)
        
        if resultado:
            return jsonify({
                'status': 'success',
                'message': 'Producto agregado correctamente',
                'producto': resultado
            }), 201
        else:
            return jsonify({
                'status': 'error',
                'message': 'Error al agregar el producto'
            }), 400
            
    except Exception as e:
        return jsonify({
            'status': 'error',
            'message': str(e)
        }), 500

# Ruta para actualizar un producto existente
@app.route('/producto/actualizar/<int:producto_id>', methods=['PUT'])
@login_required
def actualizar_producto(producto_id):
    try:
        id_empresa = session.get('id_empresa')
        empresa_db = DBEmpresa(id_empresa)
        
        datos = request.json
        producto = {
            'producto_id': producto_id,
            'nombre_producto': datos['nombre_producto'],
            'precio_compra': datos['precio_compra'],
            'precio_venta': datos['precio_venta'],
            'unidades_disponibles': datos['unidades_disponibles']
        }
        
        resultado = empresa_db.actualizar_producto(producto)
        
        if resultado:
            return jsonify({
                'status': 'success',
                'message': 'Producto actualizado correctamente'
            }), 200
        else:
            return jsonify({
                'status': 'error',
                'message': 'Error al actualizar el producto'
            }), 400
            
    except Exception as e:
        return jsonify({
            'status': 'error',
            'message': str(e)
        }), 500

# Ruta para eliminar un producto
@app.route('/producto/eliminar/<int:producto_id>', methods=['DELETE'])
@login_required
def eliminar_producto(producto_id):
    try:
        id_empresa = session.get('id_empresa')
        empresa_db = DBEmpresa(id_empresa)
        
        resultado = empresa_db.eliminar_producto(producto_id)
        
        if resultado:
            return jsonify({
                'status': 'success',
                'message': 'Producto eliminado correctamente'
            }), 200
        else:
            return jsonify({
                'status': 'error',
                'message': 'Error al eliminar el producto'
            }), 400
            
    except Exception as e:
        return jsonify({
            'status': 'error',
            'message': str(e)
        }), 500

@app.route('/clientes', methods=['GET', 'POST'])
@login_required
def clientes():
    id_empresa = session.get('id_empresa')
    empresa_db = DBEmpresa(id_empresa)

    # Obtener los parammetros del formulario
    dni = request.form.get('dni')
    nombre = request.form.get('nombre')
    tipo_cliente = request.form.get('tipo_cliente')
    start_date = request.form.get('start_date')
    end_date = request.form.get('end_date')

    data = empresa_db.get_clientes(dni=dni, 
                                   nombre=nombre, 
                                   tipo_cliente=tipo_cliente, 
                                   start_date=start_date, 
                                   end_date=end_date)

    return render_template('clientes.html', 
                         username=session['username'],
                         data=data,
                         active_page='clientes')

@app.route('/emitir_comprobante', methods=['GET', 'POST'])
@login_required
def emitir_comprobante():
    id_empresa = session.get('id_empresa')
    empresa_db = DBEmpresa(id_empresa)
    
    if request.method == 'POST':
        try:
            # Obtener los datos enviados desde el frontend
            datos = request.get_json()
            
            # Procesar el comprobante usando la función comprobante_emitido
            resultado = empresa_db.comprobante_emitido(datos)
            
            if resultado['success']:
                # Redirigir al frontend con el ID del comprobante
                return jsonify({
                    'success': True,
                    'mensaje': resultado['mensaje'],
                    'comprobante_id': resultado.get('venta_id')  # Ajusta según tu estructura
                }), 200
            else:
                return jsonify({
                    'success': False,
                    'mensaje': resultado['mensaje']
                }), 500
        
        except Exception as e:
            # Manejar errores generales
            return jsonify({
                'success': False,
                'mensaje': f'Error interno del servidor: {str(e)}'
            }), 500
    
    # Si es GET, mostrar el formulario
    data = empresa_db.get_productos()  # Obtener productos para mostrar en el formulario
    return render_template('emitir_comprobante.html',
                           username=session['username'],
                           data=data,
                           active_page='emitir_comprobante')

@app.route('/comprobante_emitido', methods=['GET', 'POST'])
@login_required
def comprobante_emitido():
    id_empresa = session.get('id_empresa')
    empresa_db = DBEmpresa(id_empresa)

    # Obtener los parámetros del formulario
    start_date = request.form.get('start_date')
    end_date = request.form.get('end_date')
    comprobante = request.form.get('comprobante')

    # Filtrar las ventas basadas en los parámetros
    data = empresa_db.get_ventas(start_date=start_date, 
                                 end_date=end_date, 
                                 comprobante=comprobante)

    return render_template('comprobante_emitido.html', 
                           username=session['username'],
                           data=data,
                           active_page='comprobante_emitido')

@app.route('/generar_pdf/<string:numero_comprobante>', methods=['GET'])
@login_required
def generar_pdf(numero_comprobante):
    id_empresa = session.get('id_empresa')
    data = consultar_venta_por_id(numero_comprobante, id_empresa)
    data_dict = json.loads(data)

    if "error" in data_dict:
        abort(404, description=data_dict["error"])

    # Generar el PDF
    pdf_buffer = generar_factura_pdf(data_dict)
    
    # Retornar el PDF como respuesta
    return send_file(
        pdf_buffer,
        mimetype='application/pdf',
        download_name=f"factura_{numero_comprobante}.pdf"
    )

# Rutas para la gestión de trabajadores
@app.route('/trabajadores')
@login_required
def trabajadores():
    id_empresa = session.get('id_empresa')
    trabajadores = DBEmpresa(id_empresa)
    data = trabajadores.get_trabajadores()
    return render_template('trabajadores.html', 
                           username=session['username'], 
                           data=data,
                           activate_page='trabajadores')

@app.route('/trabajador/<int:trabajador_id>', methods=['GET'])
def get_trabajador(trabajador_id):
    """
    Obtiene los datos de un trabajador específico.
    
    :param trabajador_id: ID del trabajador
    :return: Datos del trabajador en formato JSON
    """
    id_empresa = session.get('id_empresa')
    db = DBEmpresa(id_empresa)
    data = db.get_trabajador(trabajador_id)
    return jsonify(data)

# Rutas API para trabajadores
@app.route('/trabajador/agregar', methods=['POST'])
def agregar_trabajador():
    """API para agregar un nuevo trabajador"""
    if request.method == 'POST':
        data = request.get_json()
        id_empresa = session.get('id_empresa')
        trabajadores = DBEmpresa(id_empresa)
        result = trabajadores.agregar_trabajador(data)
        return jsonify(result)

@app.route('/trabajador/actualizar/<int:trabajador_id>', methods=['PUT'])
def actualizar_trabajador(trabajador_id):
    """API para actualizar un trabajador existente"""
    if request.method == 'PUT':
        data = request.get_json()
        id_empresa = session.get('id_empresa')
        trabajadores = DBEmpresa(id_empresa)
        result = trabajadores.actualizar_trabajador(trabajador_id, data)
        return jsonify(result)

@app.route('/trabajador/eliminar/<int:trabajador_id>', methods=['DELETE'])
def eliminar_trabajador(trabajador_id):
    """API para eliminar un trabajador"""
    if request.method == 'DELETE':
        id_empresa = session.get('id_empresa')
        trabajadores = DBEmpresa(id_empresa)
        result = trabajadores.eliminar_trabajador(trabajador_id)
        return jsonify(result)

# Rutas API para gestión de asistencia
@app.route('/asistencia/marcar-entrada', methods=['POST'])
def marcar_entrada():
    if request.method == 'POST':
        data = request.get_json()
        id_empresa = session.get('id_empresa')
        trabajadores = DBEmpresa(id_empresa)
        result = trabajadores.marcar_entrada(data)
        return jsonify(result)

@app.route('/asistencia/marcar-salida', methods=['POST'])
def marcar_salida():
    if request.method == 'POST':
        data = request.get_json()
        id_empresa = session.get('id_empresa')
        trabajadores = DBEmpresa(id_empresa)
        result = trabajadores.marcar_salida(data)
        return jsonify(result)

@app.route('/asistencia/historial/<int:trabajador_id>')
def historial_asistencia(trabajador_id):
    id_empresa = session.get('id_empresa')
    fecha_inicio = request.args.get('fechaInicio', (datetime.today() - timedelta(days=30)).strftime('%Y-%m-%d'))
    fecha_fin = request.args.get('fechaFin', datetime.today().strftime('%Y-%m-%d'))
    
    trabajadores = DBEmpresa(id_empresa)
    result = trabajadores.get_historial_asistencia(trabajador_id, fecha_inicio, fecha_fin)
    return jsonify(result)

@app.route('/chatbot', methods=['GET', 'POST'])
@login_required
def chatbot():
    # Inicializar el historial de conversación en la sesión si no existe
    if 'chat_history' not in session:
        session['chat_history'] = []

    # Inicializa la clase ChatProcessor que maneja el procesamiento de mensajes
    chat_processor = ChatProcessor(max_context_length=3)

    if request.method == 'POST':
        data = request.get_json()
        mensaje = data.get('message', '') # Se extrae el mensaje del JSON recibido

        if not mensaje:
            return jsonify({'error': 'Mensaje vacío'}), 400
        try:
            # Se procesa el mensaje usando el procesador de chat con el historial
            respuesta, nuevo_historial = chat_processor.process_message(
                mensaje, 
                session.get('id_empresa'),
                session.get('chat_history', [])
            )
            
            # Actualizar el historial en la sesión
            session['chat_history'] = nuevo_historial
            session.modified = True  
             
            return jsonify({'response': respuesta})
        except Exception as e:
            return jsonify({'error': str(e)}), 500

    return render_template('chatbot.html', 
                           username=session['username'], 
                           active_page='chatbot')


@app.route('/configuracion', methods=['GET', 'POST'])
@login_required
def configuracion():
    id_usuario = session.get('id_usuario')
    db = DBMain()

    try:
        if request.method == 'POST':
            config_data = request.get_json()
            
            # Actualizar la configuración
            success, message = db.update_user_config(id_usuario, config_data)
            
            return jsonify({
                'success': success,
                'message': message
            })

        # GET request
        data = db.get_user_config(id_usuario)
        
        return render_template('configuracion.html',
                             username=session['username'],
                             data=data,
                             active_page='configuracion')

    except Exception as e:
        return jsonify({
            'success': False,
            'message': f'Error en el servidor: {str(e)}'
        }), 500
    finally:
        db.close()

# Manejador de errores
@app.errorhandler(404)
def page_not_found(e):
    return render_template('404.html'), 404

@app.errorhandler(500)
def internal_server_error(e):
    return render_template('500.html'), 500