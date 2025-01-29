import json
import os
from google.cloud.sql.connector import Connector
import sqlalchemy
import pymysql
from typing import Optional, Dict, List, Any

class DBMain:
    def __init__(self):
        try:
            # Load configuration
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

    def get_users(self) -> Dict[str, Dict[str, Any]]:
        try:
            result = self.execute_query(
                "SELECT nombre_usuario, contraseña, id_empresa FROM usuarios"
            )
            return {
                row.nombre_usuario: {
                    'password': row.contraseña,
                    'id_empresa': row.id_empresa
                }
                for row in result
            }
        except Exception as e:
            print(f"Error retrieving users: {e}")
            return {}

    def close(self):
        """Método explícito para cerrar las conexiones"""
        if hasattr(self, 'pool'):
            self.pool.dispose()
        if hasattr(self, 'connector'):
            self.connector.close()

    def __del__(self):
        try:
            self.close()
        except:
            pass 