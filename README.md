# README.md

# Sistema de Facturación Empresarial

## Descripción

Sistema moderno de facturación desarrollado con Flask y Google Cloud SQL, diseñado para gestionar facturas, productos, clientes y reportes de manera eficiente.

## Características

- 🔐 Sistema de autenticación seguro
- 📊 Dashboard interactivo
- 🏢 Gestión multi-empresa
- 🤖 Chatbot integrado con IA
- 📈 Análisis predictivo de ventas
- 🗃️ Gestión de productos y stock
- 👥 Administración de clientes
- 📄 Generación de facturas

## Estructura del Proyecto

facturacion/
├── app/
│   ├── __init__.py
│   ├── chatbot/
│   │   ├── __init__.py
│   │   ├── chatbot.py
│   │   └── predictor.py
│   ├── company/
│   │   ├── __init__.py
│   │   ├── db_main.py
│   │   └── db_empresa.py
│   ├── static/
│   │   ├── css/
│   │   ├── js/
│   │   └── images/
│   ├── templates/
│   │   ├── login.html
│   │   ├── dashboard.html
│   │   ├── productos.html
│   │   └── facturas.html
│   └── routes.py
├── config.py
└── run.py

## Instalación

1. Clona el repositorio.
2. Instala las dependencias con `pip install -r requirements.txt`.
3. Configura la base de datos y otros parámetros en `config.py`.
4. Ejecuta la aplicación con `python run.py`.

## Uso

Accede a la aplicación a través de tu navegador en `http://localhost:5000`.
