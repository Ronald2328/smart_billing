import json
import os
from google.cloud.sql.connector import Connector
import sqlalchemy
import pymysql
from typing import Optional, Dict, Any, List
import decimal

class DBEmpresa:
    def __init__(self, id_empresa: int):
        try:
            # Cargar configuración desde archivo JSON
            config_path = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'db_config', f'db_empresa_{id_empresa}.json'))
            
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
            self.db_name = self.config['database'].replace('[id]', str(id_empresa))
            
            self.connector = Connector()
            self.pool = self.create_pool()
            self.id_empresa = id_empresa
        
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
    
    def execute_query(self, query: str, params: Optional[Dict[str, Any]] = None) -> sqlalchemy.engine.Result:
        try:
            with self.pool.connect() as conn:
                result = conn.execute(sqlalchemy.text(query), params or {})
                conn.commit()
                return result
        except Exception as e:
            print(f"Error executing query: {e}")
            raise

    def convert_decimal_to_float(self, row: Dict[str, Any]) -> Dict[str, Any]:
        return {key: float(value) if isinstance(value, (int, float, decimal.Decimal)) else value for key, value in row.items()}

    def get_ventas_mensuales(self) -> List[Dict[str, Any]]:
        query = """
        SELECT mes, ventas, ventas_anteriores as ventasAnteriores
        FROM ventas_mensuales
        ORDER BY mes
        """
        try:
            result = self.execute_query(query)
            return [self.convert_decimal_to_float(dict(row._mapping)) for row in result]
        except Exception as e:
            print(f"Error retrieving monthly sales: {e}")
            return []
    
    def get_metricas(self) -> Dict[str, Any]:
        query = """
        SELECT ventas_totales, nuevos_clientes, productos_vendidos, satisfaccion
        FROM metricas
        LIMIT 1
        """
        try:
            result = self.execute_query(query)
            row = result.fetchone()
            return self.convert_decimal_to_float(dict(row._mapping)) if row else {}
        except Exception as e:
            print(f"Error retrieving metrics: {e}")
            return {}
    
    def get_clientes(self) -> List[Dict[str, Any]]:
        query = "SELECT * FROM clientes"
        try:
            result = self.execute_query(query)
            return [self.convert_decimal_to_float(dict(row._mapping)) for row in result]
        except Exception as e:
            print(f"Error retrieving clients: {e}")

    def get_productos(self) -> List[Dict[str, Any]]:
        query = "SELECT * FROM productos"
        try:
            result = self.execute_query(query)
            return [self.convert_decimal_to_float(dict(row._mapping)) for row in result]
        except Exception as e:
            print(f"Error retrieving products: {e}")
            return []

    def get_ventas_data(self) -> Dict[str, Any]:
        ventas_mensuales = self.get_ventas_mensuales()
        return {
            'ventas_mensuales': ventas_mensuales
        }

    def get_dashboard_data(self) -> Dict[str, Any]:
        return {
            'ventas_mensuales': self.get_ventas_mensuales(),
            'metricas': self.get_metricas()
        }

    def get_productos_data(self) -> Dict[str, Any]:
        productos = self.get_productos()
        return {
            'productos': productos
        }
    
    def get_clientes_data(self) -> Dict[str, Any]:
        clientes = self.get_clientes()
        return {
            'clientes': clientes
        }
    
    def close(self):
        """Cierra explícitamente las conexiones"""
        if hasattr(self, 'pool'):
            self.pool.dispose()
        if hasattr(self, 'connector'):
            self.connector.close()
    
    def __del__(self):
        try:
            self.close()
        except:
            pass 