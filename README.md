# Sistema de Facturación Empresarial

[![Python](https://img.shields.io/badge/python-v3.9+-blue.svg)](https://www.python.org/downloads/)
[![Flask](https://img.shields.io/badge/Flask-3.1.0-green.svg)](https://flask.palletsprojects.com/)
[![Status](https://img.shields.io/badge/status-production-green.svg)]()

## 📋 Descripción

Sistema integral de facturación empresarial desarrollado con **Flask** y **Google Cloud SQL**. Diseñado para optimizar la gestión de facturas, productos, clientes y generar reportes analíticos avanzados con inteligencia artificial integrada.

## ✨ Características Principales

- 🔐 **Autenticación Segura**: Sistema robusto de login y gestión de sesiones
- 📊 **Dashboard Analítico**: Visualización en tiempo real de métricas empresariales
- 🏢 **Multi-empresa**: Soporte para gestión de múltiples empresas
- 🤖 **Chatbot IA**: Asistente inteligente para consultas y análisis predictivo
- 📈 **Analytics Avanzado**: Predicción de ventas y análisis de tendencias
- 🗃️ **Gestión de Inventario**: Control completo de productos y stock
- 👥 **CRM Integrado**: Administración completa de clientes
- 📄 **Facturación PDF**: Generación automática de comprobantes

## 🚀 Tecnologías Utilizadas

- **Backend**: Flask, SQLAlchemy, PyMySQL
- **Frontend**: HTML5, CSS3, JavaScript, Chart.js
- **Base de Datos**: Google Cloud SQL (MySQL)
- **IA/ML**: Google Generative AI, Scikit-learn
- **Cloud**: Google Cloud Platform
- **PDF**: ReportLab

## 📁 Estructura del Proyecto

```
facturacion/
├── app/
│   ├── __init__.py              # Configuración principal de Flask
│   ├── auth/
│   │   ├── routes.py           # Rutas de autenticación y negocio
│   │   └── encriptar.py        # Utilidades de encriptación
│   ├── chatbot/
│   │   ├── chatbot.py          # Procesador de chat con IA
│   │   └── predictor.py        # Modelos predictivos
│   ├── company/
│   │   ├── db_main.py          # Conexión BD principal
│   │   └── db_empresa.py       # Operaciones BD empresa
│   ├── generar_pdf/
│   │   └── generar_pdf.py      # Generador de facturas PDF
│   ├── static/                 # Archivos estáticos (CSS, JS, imágenes)
│   └── templates/              # Plantillas HTML
├── config.py                   # Configuración centralizada
├── run.py                      # Punto de entrada de la aplicación
├── requirements.txt            # Dependencias Python
├── .env.example               # Plantilla de variables de entorno
└── README.md
```

## 🔧 Instalación y Configuración

### Prerrequisitos

- Python 3.9+
- pip (gestor de paquetes de Python)
- Cuenta de Google Cloud Platform
- Base de datos MySQL en Cloud SQL

### Instalación

1. **Clonar el repositorio**
   ```bash
   git clone <url-del-repositorio>
   cd facturacion
   ```

2. **Crear entorno virtual**
   ```bash
   python -m venv trabajo01
   # Windows
   trabajo01\Scripts\activate
   # Linux/Mac
   source trabajo01/bin/activate
   ```

3. **Instalar dependencias**
   ```bash
   pip install -r requirements.txt
   ```

4. **Configurar variables de entorno**
   ```bash
   cp .env.example .env
   ```
   Edita el archivo `.env` con tus credenciales:
   ```env
   SECRET_KEY=tu_clave_secreta_aqui
   DB_INSTANCE_CONNECTION_NAME=tu_instancia_cloud_sql
   DB_USER=tu_usuario_bd
   DB_PASSWORD=tu_password_bd
   DB_NAME=nombre_base_datos
   GOOGLE_CREDENTIALS_PATH=ruta_a_credenciales.json
   ```

5. **Configurar credenciales de Google Cloud**
   - Descargar el archivo JSON de credenciales desde Google Cloud Console
   - Colocar el archivo en la raíz del proyecto
   - Actualizar la ruta en `.env`

### Ejecutar la Aplicación

```bash
python run.py
```

La aplicación estará disponible en: `http://localhost:5000`

## 📊 Funcionalidades

### Dashboard Principal
- Métricas en tiempo real de ventas y productos
- Gráficos interactivos de rendimiento
- Análisis de distribución de clientes

### Gestión de Productos
- CRUD completo de productos
- Control de inventario y stock
- Precios de compra y venta

### Gestión de Clientes
- Base de datos de clientes
- Filtros avanzados de búsqueda
- Historial de transacciones

### Facturación Electrónica
- Emisión de comprobantes
- Generación automática de PDF
- Seguimiento de ventas

### Chatbot IA
- Consultas en lenguaje natural
- Análisis predictivo de ventas
- Asistencia en tiempo real

## 🔒 Seguridad

- Variables de entorno para datos sensibles
- Encriptación de contraseñas
- Gestión segura de sesiones
- Validación de datos de entrada

## 📈 Análisis y Reportes

El sistema incluye capacidades avanzadas de análisis:
- Predicción de tendencias de ventas
- Análisis de comportamiento de clientes
- Reportes personalizables
- Métricas de rendimiento empresarial

## 🏢 Uso Empresarial

Sistema diseñado para uso empresarial y gestión integral de facturación.

---

💼 **Sistema de Facturación Empresarial** - Gestión Integral de Negocios
