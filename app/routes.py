from flask import render_template, request, redirect, url_for, flash, session
from app import app

# Usuario de prueba
USERS = {
    'admin': 'admin123'
}

# Datos de ejemplo para el dashboard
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
        {'nombre': 'Producto A', 'cantidad': 400},
        {'nombre': 'Producto B', 'cantidad': 300},
        {'nombre': 'Producto C', 'cantidad': 300},
        {'nombre': 'Producto D', 'cantidad': 200}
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

@app.route('/')
def index():
    if 'username' in session:
        return redirect(url_for('dashboard'))
    return redirect(url_for('login'))

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        
        if username in USERS and USERS[username] == password:
            session['username'] = username
            return redirect(url_for('dashboard'))
        flash('Usuario o contraseña incorrectos')
    return render_template('login.html')

@app.route('/logout')
def logout():
    session.pop('username', None)
    return redirect(url_for('login'))

@app.route('/dashboard')
def dashboard():
    if 'username' not in session:
        return redirect(url_for('login'))
    return render_template('dashboard.html', 
                         username=session['username'],
                         data=SAMPLE_DATA,
                         active_page='dashboard')

@app.route('/ventas')
def ventas():
    if 'username' not in session:
        return redirect(url_for('login'))
    return render_template('ventas.html', 
                         username=session['username'],
                         data=SAMPLE_DATA,
                         active_page='ventas')

@app.route('/productos')
def productos():
    if 'username' not in session:
        return redirect(url_for('login'))
    return render_template('productos.html', 
                         username=session['username'],
                         data=SAMPLE_DATA,
                         active_page='productos')

@app.route('/clientes')
def clientes():
    if 'username' not in session:
        return redirect(url_for('login'))
    return render_template('clientes.html', 
                         username=session['username'],
                         data=SAMPLE_DATA,
                         active_page='clientes')