# README.md

# Proyecto de Facturación

Este proyecto es una aplicación de facturación que permite a los usuarios gestionar sus facturas y productos de manera eficiente. La aplicación está construida utilizando Flask y sigue una arquitectura organizada para facilitar el desarrollo y mantenimiento.

## Estructura del Proyecto

- **app/**: Carpeta principal de la aplicación que contiene la lógica del negocio.
  - **static/**: Archivos estáticos como CSS y JavaScript.
  - **templates/**: Archivos HTML para las vistas de la aplicación.
  - **models.py**: Esquema de la base de datos.
  - **routes.py**: Rutas principales de la aplicación.
  - **utils.py**: Funciones auxiliares.
  - **__init__.py**: Inicialización de la aplicación Flask.

- **instance/**: Contiene archivos de configuración y la base de datos.
  
- **requirements.txt**: Lista de dependencias del proyecto.

- **config.py**: Configuración general de la aplicación.

- **run.py**: Archivo principal para ejecutar la aplicación.

## Instalación

1. Clona el repositorio.
2. Instala las dependencias con `pip install -r requirements.txt`.
3. Configura la base de datos y otros parámetros en `config.py`.
4. Ejecuta la aplicación con `python run.py`.

## Uso

Accede a la aplicación a través de tu navegador en `http://localhost:5000`.