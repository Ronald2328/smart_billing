from flask import render_template, request, redirect, url_for, flash, session
from functools import wraps
from werkzeug.security import check_password_hash
from app import app
from app.company.db_main import DBMain
from app.company.db_empresa import DBEmpresa
import json
import os

# Agrega esta línea para la clave secreta
app.secret_key = 'novadatapiura2025'

# Obtener usuarios de la base de datos
db = DBMain()
USERS = db.get_users()

# Decorador para proteger rutas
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
        if username in USERS:
            user = USERS[username]
            if user['password'] == password:
                session['username'] = username
                session['id_empresa'] = user['id_empresa']  # Guardamos el id_empresa en la sesión
                session.permanent = True
                

                # Cargar el archivo JSON de la empresa correspondiente
                empresa_id = user['id_empresa']
                empresa_file = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'db_config', f'db_empresa_{empresa_id}.json'))
                if os.path.exists(empresa_file):
                    with open(empresa_file, 'r') as file:
                        empresa_data = json.load(file)
                        session['empresa_data'] = empresa_data  # Guardamos los datos de la empresa en la sesión
                else:
                    flash('No se encontró la información de la empresa.')
                    return redirect(url_for('login'))

                return redirect(url_for('dashboard'))
        
        flash('Usuario o contraseña incorrectos')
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
    data = None

    return render_template('clientes.html', 
                         username=session['username'],
                         data=data,
                         active_page='clientes')

# Manejador de errores
@app.errorhandler(404)
def page_not_found(e):
    return render_template('404.html'), 404

@app.errorhandler(500)
def internal_server_error(e):
    return render_template('500.html'), 500