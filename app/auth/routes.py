from flask import jsonify, render_template, request, redirect, url_for, flash, session
from functools import wraps
from app import app
from app.company.db_empresa import DBEmpresa
from app.company.db_main import DBMain
from app.chatbot.chatbot import ChatProcessor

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
    data = empresa_db.get_dashboard_data()

    return render_template('dashboard.html', 
                         username=session['username'],
                         data=data,
                         active_page='dashboard')

@app.route('/ventas')
@login_required
def ventas():
    id_empresa = session.get('id_empresa')
    empresa_db = DBEmpresa(id_empresa)
    data = empresa_db.get_ventas_data()
    
    return render_template('ventas.html', 
                         username=session['username'],
                         data=data,
                         active_page='ventas')

@app.route('/productos')
@login_required
def productos():
    id_empresa = session.get('id_empresa')
    empresa_db = DBEmpresa(id_empresa)
    data = empresa_db.get_productos_data()

    return render_template('productos.html', 
                         username=session['username'],
                         data=data,
                         active_page='productos')

@app.route('/clientes')
@login_required
def clientes():
    id_empresa = session.get('id_empresa')
    empresa_db = DBEmpresa(id_empresa)
    data = empresa_db.get_clientes_data()

    return render_template('clientes.html', 
                         username=session['username'],
                         data=data,
                         active_page='clientes')

@app.route('/facturas', methods=['GET', 'POST'])
@login_required
def facturas():
   id_empresa = session.get('id_empresa')
   empresa_db = DBEmpresa(id_empresa)

   if request.method == 'POST':
       datos_factura = request.get_json()
       # Lógica pendiente
       pass

   # GET request
   data = None
   return render_template('facturas.html', 
                        username=session['username'],
                        data=data,
                        active_page='facturas')

@app.route('/boletas', methods=['GET', 'POST']) 
@login_required
def boletas():
   id_empresa = session.get('id_empresa')
   empresa_db = DBEmpresa(id_empresa)

   if request.method == 'POST':
       datos_boleta = request.get_json()
       # Lógica pendiente
       pass

   # GET request
   data = None
   return render_template('boletas.html',
                        username=session['username'],
                        data=data,
                        active_page='boletas')

@app.route('/chatbot', methods=['GET', 'POST'])
@login_required
def chatbot():
    # Inicializa la clase ChatProcessor que maneja el procesamiento de mensajes
    chat_processor = ChatProcessor()

    if request.method == 'POST':
        data = request.get_json()
        mensaje = data.get('message', '') # Se extrae el mensaje del JSON recibido

        if not mensaje:
            return jsonify({'error': 'Mensaje vacío'}), 400
        try:
            respuesta = chat_processor.process_message(mensaje) # Se procesa el mensaje usando el procesador de chat
            return jsonify({'response': respuesta})
        except Exception as e:
            return jsonify({'error': str(e)}), 500

    return render_template('chatbot.html', username=session['username'], active_page='chatbot')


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