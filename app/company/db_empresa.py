import mysql.connector
import json
import os

class DBEmpresa:
    def __init__(self, id_empresa):
        self.config_path = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'db_config', f'db_empresa_{id_empresa}.json'))
        if os.path.exists(self.config_path):
            with open(self.config_path, "r") as file:
                self.config = json.load(file)
        else:
            raise FileNotFoundError(f"El archivo de configuración de la empresa {id_empresa} no existe.")

    def get_connection(self):
        try:
            conn = mysql.connector.connect(**self.config)
            return conn
        except mysql.connector.Error as err:
            print(f"Error al conectar con la base de datos de la empresa: {err}")
            return None

    def execute_query(self, query, params=None):
        conn = self.get_connection()
        if conn:
            try:
                cursor = conn.cursor(dictionary=True)
                cursor.execute(query, params or ())
                results = cursor.fetchall()
                cursor.close()
                return results
            except mysql.connector.Error as err:
                print(f"Error al ejecutar la consulta: {err}")
                return None
            finally:
                if conn.is_connected():
                    conn.close()
        return None

    def get_ventas_mensuales(self):
        query = """
        SELECT mes, ventas, ventas_anteriores
        FROM ventas_mensuales
        ORDER BY mes
        """
        ventas_mensuales = self.execute_query(query)
        if ventas_mensuales:
            return [
                {
                    'mes': row['mes'],
                    'ventas': row['ventas'],
                    'ventasAnteriores': row['ventas_anteriores']
                }
                for row in ventas_mensuales
            ]
        return []

    def get_metricas(self):
        query = """
        SELECT ventas_totales, nuevos_clientes, productos_vendidos, satisfaccion
        FROM metricas
        LIMIT 1
        """
        metricas = self.execute_query(query)
        if metricas:
            return {
                'ventas_totales': metricas[0]['ventas_totales'],
                'nuevos_clientes': metricas[0]['nuevos_clientes'],
                'productos_vendidos': metricas[0]['productos_vendidos'],
                'satisfaccion': metricas[0]['satisfaccion']
            }
        return {}
    
    def get_productos(self):
        query = """
        SELECT *
        FROM productos
        """
        productos = self.execute_query(query)
        if productos:
            return [
                {
                    'id': row['id_producto'],
                    'nombre': row['nombre_producto'],
                    'precio': row['precio_venta'],
                    'stock': row['total_unidades']
                }
                for row in productos
            ]
        return{}
    
    def get_ventas_data(self):
        ventas_mensuales = self.get_ventas_mensuales()
        # Convertir los valores Decimal a float
        for item in ventas_mensuales:
            item['ventas'] = float(item['ventas'])
            item['ventasAnteriores'] = float(item['ventasAnteriores'])

        return {
            'ventas_mensuales': ventas_mensuales
        }

    def get_dashboard_data(self):
        # Función que obtiene tanto las ventas mensuales como las métricas
        ventas_mensuales = self.get_ventas_mensuales()
        metricas = self.get_metricas()

        # Convertir los valores Decimal a float
        for item in ventas_mensuales:
            item['ventas'] = float(item['ventas'])
            item['ventasAnteriores'] = float(item['ventasAnteriores'])

        metricas['ventas_totales'] = float(metricas['ventas_totales'])
        metricas['satisfaccion'] = float(metricas['satisfaccion'])

        return {
            'ventas_mensuales': ventas_mensuales,
            'metricas': metricas
        }

    def get_productos_data(self):
        productos = self.get_productos()

        # Convertir los valores Decimal a float
        for item in productos:
            item['precio'] = float(item['precio'])
        
        return {
            'productos': productos
        }
