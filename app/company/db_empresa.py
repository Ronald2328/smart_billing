from datetime import datetime, timedelta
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

    def get_ventas(self, start_date: Optional[str] = None, end_date: Optional[str] = None, 
                   comprobante: Optional[str] = None) -> Dict[str, Any]:

        query = "SELECT * FROM Ventas"
        params = {}

        # Filtro por fechas
        if start_date and end_date:
            query += " WHERE fecha BETWEEN :start_date AND :end_date"
            params['start_date'] = start_date
            params['end_date'] = end_date
        elif start_date:
            query += " WHERE fecha >= :start_date"
            params['start_date'] = start_date
        elif end_date:
            query += " WHERE fecha <= :end_date"
            params['end_date'] = end_date

        # Filtro por número de comprobante
        if comprobante:
            if "WHERE" in query:
                query += " AND numero_comprobante LIKE :comprobante"
            else:
                query += " WHERE numero_comprobante LIKE :comprobante"
            params['comprobante'] = f"%{comprobante}%"

        # Limitar a las últimas 100 ventas si no hay filtros
        if not start_date and not end_date and not comprobante:
            query += " ORDER BY fecha DESC LIMIT 100"
        else:
            # Si hay algún filtro de búsqueda, obtenemos todos los resultados
            query += " ORDER BY fecha DESC"

        try:
            result = self.execute_query(query, params)
            return {
                'ventas': [self.convert_decimal_to_float(dict(row._mapping)) for row in result]
            }
        except Exception as e:
            print(f"Error retrieving ventas: {e}")
            return {}

    def get_clientes(self, page: int = 1, page_size: int = 1000) -> Dict[str, Any]:
        offset = (page - 1) * page_size
        query = "SELECT * FROM Clientes LIMIT :limit OFFSET :offset"
        
        params = {
            'limit': page_size,
            'offset': offset
        }

        try:
            result = self.execute_query(query, params)
            return {
                'clientes': [self.convert_decimal_to_float(dict(row._mapping)) for row in result]
            }
        except Exception as e:
            print(f"Error retrieving clients: {e}")
            return {}

    def get_productos(self, page: int = 1, page_size: int = 1000) -> Dict[str, Any]:
        offset = (page - 1) * page_size
        query = "SELECT * FROM Productos LIMIT :limit OFFSET :offset"
        
        params = {
            'limit': page_size,
            'offset': offset
        }

        try:
            result = self.execute_query(query, params)
            return {
                'productos': [self.convert_decimal_to_float(dict(row._mapping)) for row in result]
            }
        except Exception as e:
            print(f"Error retrieving products: {e}")
            return {}

    def get_distribucion_clientes(self, page: int = 1, page_size: int = 1000) -> Dict[str, Any]:
        offset = (page - 1) * page_size
        query = "SELECT * FROM DistribucionClientes LIMIT :limit OFFSET :offset"
        
        params = {
            'limit': page_size,
            'offset': offset
        }

        try:
            result = self.execute_query(query, params)
            return {
                'distribucion_clientes': [self.convert_decimal_to_float(dict(row._mapping)) for row in result]
            }
        except Exception as e:
            print(f"Error retrieving distribution: {e}")
            return {}

    def get_conversaciones_chatbot(self, page: int = 1, page_size: int = 1000) -> Dict[str, Any]:
        offset = (page - 1) * page_size
        query = "SELECT * FROM ConversacionesChatbot LIMIT :limit OFFSET :offset"
        
        params = {
            'limit': page_size,
            'offset': offset
        }

        try:
            result = self.execute_query(query, params)
            return {
                'conversaciones_chatbot': [self.convert_decimal_to_float(dict(row._mapping)) for row in result]
            }
        except Exception as e:
            print(f"Error retrieving chatbot conversations: {e}")
            return {}

    def get_fecha_inicio_fin_mes(self):
        today = datetime.today()

        # Primer día del mes a las 00:00:00
        start_date = today.replace(day=1, hour=0, minute=0, second=0, microsecond=0)
        
        # Último día del mes a las 23:59:59
        next_month = today.month % 12 + 1
        next_year = today.year if today.month < 12 else today.year + 1
        end_date = datetime(next_year, next_month, 1) - timedelta(days=1)
        end_date = end_date.replace(hour=23, minute=59, second=59, microsecond=999999)
        
        return start_date, end_date

    def get_ventas_del_mes(self) -> float:
        # Obtener las fechas de inicio y fin del mes
        start_date, end_date = self.get_fecha_inicio_fin_mes()

        # Convertir las fechas a formato 'YYYY-MM-DD HH:MM:SS' para la consulta
        start_date_str = start_date.strftime('%Y-%m-%d %H:%M:%S')
        end_date_str = end_date.strftime('%Y-%m-%d %H:%M:%S')

        query = """
        SELECT SUM(monto) AS ventas_mes
        FROM Ventas
        WHERE fecha BETWEEN :start_date AND :end_date
        """
        result = self.execute_query(query, {'start_date': start_date_str, 'end_date': end_date_str})
        return result.fetchone()[0] if result else 0.0

    def get_producto_mas_vendido(self) -> str:
        # Obtener las fechas de inicio y fin del mes
        start_date, end_date = self.get_fecha_inicio_fin_mes()

        query = """
        SELECT p.nombre, SUM(vp.cantidad_unidades) AS total_unidades
        FROM Venta_Producto vp
        JOIN Productos p ON vp.producto_id = p.id
        JOIN Ventas v ON vp.venta_id = v.id
        WHERE v.fecha BETWEEN :start_date AND :end_date
        GROUP BY p.id
        ORDER BY total_unidades DESC
        LIMIT 1
        """
        
        result = self.execute_query(query, {'start_date': start_date, 'end_date': end_date})
        return result.fetchone()[0] if result else 'N/A'

    def get_total_unidades_vendidas(self) -> int:
        # Obtener las fechas de inicio y fin del mes
        start_date, end_date = self.get_fecha_inicio_fin_mes()

        query = """
        SELECT SUM(cantidad_unidades) AS total_unidades
        FROM Ventas
        WHERE fecha BETWEEN :start_date AND :end_date
        """
        result = self.execute_query(query, {'start_date': start_date, 'end_date': end_date})
        return result.fetchone()[0] if result else 0
    
    def get_dashboard_data(self) -> Dict[str, Any]:
        # Obtener las métricas
        ventas_del_mes = self.get_ventas_del_mes()
        producto_mas_vendido = self.get_producto_mas_vendido()
        total_unidades_vendidas = self.get_total_unidades_vendidas()

        # Devolver todo en un solo diccionario bajo la clave 'metrica'
        return {
            'metrica': {
                'ventas_del_mes': ventas_del_mes,
                'producto_mas_vendido': producto_mas_vendido,
                'total_unidades_vendidas': total_unidades_vendidas
            }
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

if __name__ == '__main__':
    db = DBEmpresa(1)
    print("ventas: \n")
    print(db.get_ventas())
    print("\n clientes: \n")
    print(db.get_clientes())
    print("\n productos: \n")
    print(db.get_productos())
    db.close()