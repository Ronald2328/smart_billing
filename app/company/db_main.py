import mysql.connector
import json
import os

class DBMain:
    def __init__(self):
        config_path = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'db_config', 'db_main.json'))
        with open(config_path, "r") as file:
            self.config = json.load(file)

    def get_users(self):
        try:
            conn = mysql.connector.connect(**self.config)
            cursor = conn.cursor(dictionary=True)
            cursor.execute("SELECT nombre_usuario, contraseña, id_empresa FROM usuarios")
            resultados = cursor.fetchall()
            users = {row['nombre_usuario']: {'password': row['contraseña'], 'id_empresa': row['id_empresa']} for row in resultados}
            return users
        except mysql.connector.Error as err:
            print(f"Error al conectar con la base de datos: {err}")
            return {}
        finally:
            if cursor:
                cursor.close()
            if conn and conn.is_connected():
                conn.close()
