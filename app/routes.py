from flask import render_template, request, redirect, url_for, flash, session
from functools import wraps
from werkzeug.security import generate_password_hash, check_password_hash
import os
from app import app

# Configuración de seguridad
app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY', 'generate-a-secure-key-here')
app.config['PERMANENT_SESSION_LIFETIME'] = 1800  # 30 minutos

# Usuario de prueba con contraseña hasheada
USERS = {
    'admin': generate_password_hash('admin123')
}

# Datos de ejemplo para el dashboard (manteniendo los datos originales)
SAMPLE_DATA = {
    'ventas_mensuales': [
        {'mes': 'Ene', 'ventas': 4000, 'ventasAnteriores': 3000},
        {'mes': 'Feb', 'ventas': 3000, 'ventasAnteriores': 2800},
        {'mes': 'Mar', 'ventas': 5000, 'ventasAnteriores': 4200},
        {'mes': 'Abr', 'ventas': 2780, 'ventasAnteriores': 2900},
        {'mes': 'May', 'ventas': 4890, 'ventasAnteriores': 3800},
        {'mes': 'Jun', 'ventas': 3390, 'ventasAnteriores': 3200}
    ],
    'productos_vendidos': [
        {'nombre': 'Producto A', 'cantidad': 400, 'precio': 50.00},
        {'nombre': 'Producto B', 'cantidad': 300, 'precio': 75.50},
        {'nombre': 'Producto C', 'cantidad': 300, 'precio': 35.25},
        {'nombre': 'Producto D', 'cantidad': 200, 'precio': 120.00}
    ],
    'metricas': {
        'ventas_totales': 45231.89,
        'nuevos_clientes': 2350,
        'productos_vendidos': 1234,
        'satisfaccion': 4.8
    },
    'clientes': {
        'total': 2350,
        'nuevos_mes': 180,
        'tasa_retencion': 85.4,
        'distribucion_tipo': [
            {'tipo': 'Premium', 'cantidad': 450},
            {'tipo': 'Regular', 'cantidad': 1200},
            {'tipo': 'Ocasional', 'cantidad': 700}
        ],
        'ultimos_clientes': [
            {'id': '001', 'nombre': 'Juan Pérez', 'tipo': 'Premium', 'ultima_compra': '2024-01-20', 'total_compras': 2500.00},
            {'id': '002', 'nombre': 'María García', 'tipo': 'Regular', 'ultima_compra': '2024-01-19', 'total_compras': 1200.50},
            {'id': '003', 'nombre': 'Carlos López', 'tipo': 'Premium', 'ultima_compra': '2024-01-18', 'total_compras': 3100.75},
            {'id': '004', 'nombre': 'Ana Martínez', 'tipo': 'Ocasional', 'ultima_compra': '2024-01-15', 'total_compras': 450.25},
            {'id': '005', 'nombre': 'Pedro Sánchez', 'tipo': 'Regular', 'ultima_compra': '2024-01-14', 'total_compras': 890.00}
        ],
        'historial_clientes': [
            {'mes': 'Ago', 'total': 1950},
            {'mes': 'Sep', 'total': 2050},
            {'mes': 'Oct', 'total': 2150},
            {'mes': 'Nov', 'total': 2250},
            {'mes': 'Dic', 'total': 2300},
            {'mes': 'Ene', 'total': 2350}
        ]
    }
}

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
        
        if username in USERS and check_password_hash(USERS[username], password):
            session['username'] = username
            session.permanent = True
            return redirect(url_for('dashboard'))
        flash('Usuario o contraseña incorrectos')
    return render_template('login.html')

@app.route('/logout')
def logout():
    session.clear()
    flash('Has cerrado sesión exitosamente')
    return redirect(url_for('login'))

@app.route('/dashboard')
@login_required
def dashboard():
    return render_template('dashboard.html', 
                         username=session['username'],
                         data=SAMPLE_DATA,
                         active_page='dashboard')

@app.route('/ventas')
@login_required
def ventas():
    return render_template('ventas.html', 
                         username=session['username'],
                         data=SAMPLE_DATA,
                         active_page='ventas')

@app.route('/productos')
@login_required
def productos():
    return render_template('productos.html', 
                         username=session['username'],
                         data=SAMPLE_DATA,
                         active_page='productos')

@app.route('/clientes')
@login_required
def clientes():
    return render_template('clientes.html', 
                         username=session['username'],
                         data=SAMPLE_DATA,
                         active_page='clientes')

# Manejador de errores
@app.errorhandler(404)
def page_not_found(e):
    return render_template('404.html'), 404

@app.errorhandler(500)
def internal_server_error(e):
    return render_template('500.html'), 500