import json
import os
from google.cloud.sql.connector import Connector
import sqlalchemy
import pymysql
import bcrypt
from typing import Optional, Dict, List, Any, Tuple
from flask import session, flash

class DBMain:
    def __init__(self):
        try:
            config_path = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'db_config', 'db_main.json'))
            
            if not os.path.exists(config_path):
                raise FileNotFoundError(f"Configuration file not found at: {config_path}")
            
            with open(config_path, "r") as file:
                self.config = json.load(file)
            
            required_fields = ['instance_connection_name', 'user', 'password', 'database']
            missing_fields = [field for field in required_fields if not self.config.get(field)]
            
            if missing_fields:
                raise ValueError(f"Missing required configuration fields: {', '.join(missing_fields)}")
            
            self.instance_connection_name = self.config['instance_connection_name']
            self.db_user = self.config['user']
            self.db_pass = self.config['password']
            self.db_name = self.config['database']
            
            self.connector = Connector()
            self.pool = self.create_pool()
            
        except Exception as e:
            print(f"Error initializing database connection: {e}")
            raise

    def getconn(self) -> pymysql.connections.Connection:
        try:
            conn: pymysql.connections.Connection = self.connector.connect(
                self.instance_connection_name,
                "pymysql",
                user=self.db_user,
                password=self.db_pass,
                db=self.db_name
            )
            return conn
        except Exception as e:
            print(f"Error creating connection: {e}")
            raise

    def create_pool(self) -> sqlalchemy.engine.Engine:
        return sqlalchemy.create_engine(
            "mysql+pymysql://",
            creator=self.getconn,
            pool_size=5,
            max_overflow=2,
            pool_timeout=30,
            pool_recycle=1800
        )

    def execute_query(self, query: str, parameters: Optional[Dict[str, Any]] = None) -> sqlalchemy.engine.Result:
        try:
            with self.pool.connect() as conn:
                result = conn.execute(sqlalchemy.text(query), parameters or {})
                conn.commit()
                return result
        except Exception as e:
            print(f"Error executing query: {e}")
            raise

    def get_user(self, username: str) -> Optional[Dict[str, Any]]:
        try:
            result = self.execute_query(
                "SELECT id_usuario, nombre_usuario, contraseña, id_empresa FROM usuarios WHERE nombre_usuario = :username",
                {"username": username}
            )
            row = result.fetchone()
            
            if row:
                return {
                    "id_usuario": row.id_usuario,
                    "username": row.nombre_usuario,
                    "password": row.contraseña,
                    "id_empresa": row.id_empresa
                }
            return None
        except Exception as e:
            print(f"Error retrieving user: {e}")
            return None

    def authenticate_user(self, username: str, password: str) -> bool:
        """
        Autentica al usuario y configura la sesión
        """
        try:
            user = self.get_user(username)
            
            if user and bcrypt.checkpw(password.encode('utf-8'), user['password'].encode('utf-8')):
                session['username'] = username
                session['id_usuario'] = user['id_usuario']
                session['id_empresa'] = user['id_empresa']
                session.permanent = True
                
                # Cargar datos de la empresa
                self.load_empresa_data(user['id_empresa'])
                return True
            
            flash('Usuario o contraseña incorrectos')
            return False
            
        except Exception as e:
            print(f"Error in authentication: {e}")
            flash('Error en el sistema de autenticación')
            return False

    def load_empresa_data(self, empresa_id: int) -> None:
        """
        Carga los datos de la empresa en la sesión
        """
        try:
            empresa_file = os.path.abspath(os.path.join(
                os.path.dirname(__file__), 
                '..', 
                'db_config', 
                f'db_empresa_{empresa_id}.json'
            ))
            
            if not os.path.exists(empresa_file):
                raise FileNotFoundError(f"Empresa configuration file not found: {empresa_file}")
                
            with open(empresa_file, 'r') as file:
                empresa_data = json.load(file)
                session['empresa_data'] = empresa_data
                
        except Exception as e:
            print(f"Error loading empresa data: {e}")
            flash('Error al cargar datos de la empresa')
            raise

    def get_user_config(self, id_usuario: int) -> Optional[Dict[str, Any]]:
        """
        Obtiene la configuración actual del usuario
        """
        try:
            result = self.execute_query(
                """
                SELECT email, telefono 
                FROM usuarios 
                WHERE id_usuario = :id_usuario
                """,
                {"id_usuario": id_usuario}
            )
            row = result.fetchone()
            
            if row:
                return {
                    "email": row.email,
                    "telefono": row.telefono
                }
            return None
        except Exception as e:
            print(f"Error retrieving user configuration: {e}")
            return None

    def verify_password(self, id_usuario: int, current_password: str) -> bool:
        """
        Verifica si la contraseña actual es correcta
        """
        try:
            result = self.execute_query(
                """
                SELECT contraseña 
                FROM usuarios 
                WHERE id_usuario = :id_usuario
                """,
                {"id_usuario": id_usuario}
            )
            row = result.fetchone()
            
            if row and row.contraseña:
                return bcrypt.checkpw(
                    current_password.encode('utf-8'),
                    row.contraseña.encode('utf-8')
                )
            return False
        except Exception as e:
            print(f"Error verifying password: {e}")
            return False

    def update_user_config(self, id_usuario: int, config_data: Dict[str, Any]) -> Tuple[bool, str]:
        """
        Actualiza la configuración del usuario
        """
        try:
            update_fields = []
            params = {"id_usuario": id_usuario}

            if config_data.get('email'):
                update_fields.append("email = :email")
                params['email'] = config_data['email']

            if config_data.get('telefono'):
                update_fields.append("telefono = :telefono")
                params['telefono'] = config_data['telefono']

            if config_data.get('new_password'):
                if not config_data.get('current_password'):
                    return False, "Debe proporcionar la contraseña actual"

                if not self.verify_password(id_usuario, config_data['current_password']):
                    return False, "Contraseña actual incorrecta"

                hashed_password = bcrypt.hashpw(
                    config_data['new_password'].encode('utf-8'),
                    bcrypt.gensalt()
                ).decode('utf-8')
                
                update_fields.append("contraseña = :new_password")
                params['new_password'] = hashed_password

            if not update_fields:
                return False, "No se proporcionaron campos para actualizar"

            query = f"""
                UPDATE usuarios 
                SET {', '.join(update_fields)}
                WHERE id_usuario = :id_usuario
            """
            
            self.execute_query(query, params)
            return True, "Configuración actualizada correctamente"

        except Exception as e:
            print(f"Error updating user configuration: {e}")
            return False, f"Error al actualizar la configuración: {str(e)}"

    def close(self):
        if hasattr(self, 'pool'):
            self.pool.dispose()
        if hasattr(self, 'connector'):
            self.connector.close()

    def __del__(self):
        try:
            self.close()
        except:
            pass