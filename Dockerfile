# Usa una imagen base de Python
FROM python:3.12.3-slim

# Instalar dependencias necesarias para mysqlclient (si lo usas)
RUN apt-get update && apt-get install -y \
    pkg-config \
    libmariadb-dev \
    && rm -rf /var/lib/apt/lists/*

# Establece el directorio de trabajo dentro del contenedor
WORKDIR /app

# Copia los archivos del proyecto al contenedor
COPY . /app

# Instala las dependencias desde requirements.txt
RUN pip install --no-cache-dir -r requirements.txt

# Expón el puerto en el que la app estará corriendo
EXPOSE 8080

# Comando para iniciar la aplicación con Gunicorn
CMD ["gunicorn", "-b", "0.0.0.0:8080", "run:app"]

