from datetime import datetime, timedelta
import json
import os
from google.cloud.sql.connector import Connector
import sqlalchemy
import pymysql
from typing import Optional, Dict, Any, List
import decimal

class DBEmpresa:
    """
    Clase de interfaz de base de datos para manejar operaciones específicas de la empresa.
    
    :param id_empresa: Identificador de la empresa usado para inicializar la conexión
    :type id_empresa: int
    """
    
    def __init__(self, id_empresa: int):
        try:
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
        """
        Crea una nueva conexión a la base de datos.
        
        :return: Objeto de conexión a la base de datos
        :rtype: pymysql.connections.Connection
        :raises: Exception si falla la creación de la conexión
        """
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
        """
        Crea un pool de conexiones.
        
        :return: Instancia del motor SQLAlchemy
        :rtype: sqlalchemy.engine.Engine
        """
        return sqlalchemy.create_engine(
            "mysql+pymysql://",
            creator=self.getconn,
            pool_size=5,
            max_overflow=2,
            pool_timeout=30,
            pool_recycle=1800
        )
    
    def execute_query(self, query: str, params: Optional[Dict[str, Any]] = None) -> sqlalchemy.engine.Result:
        """
        Ejecuta una consulta SQL con parámetros opcionales.
        
        :param query: Cadena de consulta SQL
        :type query: str
        :param params: Parámetros de la consulta
        :type params: Optional[Dict[str, Any]]
        :return: Resultado de la consulta
        :rtype: sqlalchemy.engine.Result
        :raises: Exception si falla la ejecución de la consulta
        """
        try:
            with self.pool.connect() as conn:
                result = conn.execute(sqlalchemy.text(query), params or {})
                conn.commit()
                return result
        except Exception as e:
            print(f"Error executing query: {e}")
            raise

    def convert_decimal_to_float(self, row: Dict[str, Any]) -> Dict[str, Any]:
        """
        Convierte tipos Decimal a float en un diccionario de fila.
        
        :param row: Fila de base de datos como diccionario
        :type row: Dict[str, Any]
        :return: Fila con valores Decimal convertidos a float
        :rtype: Dict[str, Any]
        """
        return {key: float(value) if isinstance(value, (int, float, decimal.Decimal)) else value 
                for key, value in row.items()}

    def get_ventas(self, start_date: Optional[str] = None, end_date: Optional[str] = None,
                   comprobante: Optional[str] = None) -> Dict[str, Any]:
        """
        Recupera registros de ventas con filtros opcionales.
        
        :param start_date: Filtro de fecha inicial
        :param end_date: Filtro de fecha final
        :param comprobante: Filtro de número de comprobante
        :return: Diccionario conteniendo registros de ventas
        """
        query = "SELECT * FROM Ventas"
        params = {}
        conditions = []

        if start_date and end_date:
            conditions.append("fecha_venta BETWEEN :start_date AND :end_date")
            params['start_date'] = start_date
            params['end_date'] = end_date
        elif start_date:
            conditions.append("fecha_venta >= :start_date")
            params['start_date'] = start_date
        elif end_date:
            conditions.append("fecha_venta <= :end_date")
            params['end_date'] = end_date

        if comprobante:
            conditions.append("numero_comprobante LIKE :comprobante")
            params['comprobante'] = f"%{comprobante}%"

        if conditions:
            query += " WHERE " + " AND ".join(conditions)

        query += " ORDER BY fecha_venta DESC"

        if not conditions:
            query += " LIMIT 100"

        try:
            result = self.execute_query(query, params)
            return {'ventas': [self.convert_decimal_to_float(dict(row._mapping)) for row in result]}
        except Exception as e:
            print(f"Error retrieving ventas: {e}")
            return {}

    def get_clientes(self, dni: Optional[str] = None, nombre: Optional[str] = None, 
                    tipo_cliente: Optional[str] = None, start_date: Optional[str] = None, 
                    end_date: Optional[str] = None) -> Dict[str, Any]:
        """
        Recupera registros de clientes con filtros opcionales.
        
        :param dni: Filtro de número de documento
        :param nombre: Filtro de nombre del cliente
        :param tipo_cliente: Filtro de tipo de cliente
        :param start_date: Filtro de fecha inicial de última compra
        :param end_date: Filtro de fecha final de última compra
        :return: Diccionario conteniendo registros de clientes
        """
        query = "SELECT * FROM Clientes"
        params = {}
        conditions = []

        if dni:
            conditions.append("dni = :dni")
            params['dni'] = dni

        if nombre:
            conditions.append("nombre LIKE :nombre")
            params['nombre'] = f"%{nombre}%"

        if tipo_cliente:
            conditions.append("tipo_cliente = :tipo_cliente")
            params['tipo_cliente'] = tipo_cliente

        if start_date and end_date:
            conditions.append("ultima_compra BETWEEN :start_date AND :end_date")
            params['start_date'] = start_date
            params['end_date'] = end_date
        elif start_date:
            conditions.append("ultima_compra >= :start_date")
            params['start_date'] = start_date
        elif end_date:
            conditions.append("ultima_compra <= :end_date")
            params['end_date'] = end_date

        if conditions:
            query += " WHERE " + " AND ".join(conditions)

        query += " ORDER BY ultima_compra DESC"

        if not conditions:
            query += " LIMIT 100"

        try:
            result = self.execute_query(query, params)
            return {'clientes': [self.convert_decimal_to_float(dict(row._mapping)) for row in result]}
        except Exception as e:
            print(f"Error retrieving clients: {e}")
            return {}

    def get_productos(self) -> Dict[str, Any]:
        """
        Recupera todos los registros de productos.
        
        :return: Diccionario conteniendo registros de productos
        :rtype: Dict[str, Any]
        """
        query = "SELECT * FROM Productos"
        try:
            result = self.execute_query(query)
            return {'productos': [self.convert_decimal_to_float(dict(row._mapping)) for row in result]}
        except Exception as e:
            print(f"Error retrieving products: {e}")
            return {}
        
    def get_venta_producto(self, start_date: Optional[str] = None, end_date: Optional[str] = None,
                            comprobante: Optional[str] = None) -> Dict[str, Any]:
        """
        Recupera relaciones venta-producto con filtros opcionales.
        
        :param start_date: Filtro de fecha inicial
        :type start_date: Optional[str]
        :param end_date: Filtro de fecha final
        :type end_date: Optional[str]
        :param comprobante: Filtro de número de comprobante
        :type comprobante: Optional[str]
        :return: Diccionario conteniendo relaciones venta-producto
        :rtype: Dict[str, Any]
        """
        query = """
            SELECT vp.venta_id, vp.producto_id, vp.cantidad_producto 
            FROM Venta_Producto vp
            JOIN Ventas v ON vp.venta_id = v.venta_id
        """
        params = {}
        conditions = []

        if start_date and end_date:
            conditions.append("v.fecha_venta BETWEEN :start_date AND :end_date")
            params['start_date'] = start_date
            params['end_date'] = end_date
        elif start_date:
            conditions.append("v.fecha_venta >= :start_date")
            params['start_date'] = start_date
        elif end_date:
            conditions.append("v.fecha_venta <= :end_date")
            params['end_date'] = end_date

        if comprobante:
            conditions.append("v.numero_comprobante LIKE :comprobante")
            params['comprobante'] = f"%{comprobante}%"

        if conditions:
            query += " WHERE " + " AND ".join(conditions)

        query += " ORDER BY v.fecha_venta DESC"

        try:
            result = self.execute_query(query, params)
            return {'venta_producto': [self.convert_decimal_to_float(dict(row._mapping)) for row in result]}
        except Exception as e:
            print(f"Error retrieving sale products: {e}")
            return {}

    def get_distribucion_clientes(self) -> Dict[str, Any]:
        """
        Recupera estadísticas de distribución de clientes.
        
        :return: Diccionario conteniendo datos de distribución de clientes
        :rtype: Dict[str, Any]
        """
        query = "SELECT * FROM Distribucion_Clientes"
        try:
            result = self.execute_query(query)
            return {'distribucion_clientes': [self.convert_decimal_to_float(dict(row._mapping)) for row in result]}
        except Exception as e:
            print(f"Error retrieving distribution: {e}")
            return {}

    def get_conversaciones_chatbot(self) -> Dict[str, Any]:
        """
        Recupera registros de conversaciones del chatbot.
        
        :return: Diccionario conteniendo conversaciones del chatbot
        :rtype: Dict[str, Any]
        """
        query = "SELECT * FROM Conversaciones_Chatbot"
        try:
            result = self.execute_query(query)
            return {'conversaciones_chatbot': [self.convert_decimal_to_float(dict(row._mapping)) for row in result]}
        except Exception as e:
            print(f"Error retrieving chatbot conversations: {e}")
            return {}

    def get_fecha_inicio_fin_mes(self):
        """
        Calcula fechas de inicio y fin del mes actual.
        
        :return: Tupla conteniendo objetos datetime de inicio y fin
        :rtype: tuple[datetime, datetime]
        """
        today = datetime.today()
        start_date = today.replace(day=1, hour=0, minute=0, second=0, microsecond=0)
        next_month = today.month % 12 + 1
        next_year = today.year if today.month < 12 else today.year + 1
        end_date = datetime(next_year, next_month, 1) - timedelta(days=1)
        end_date = end_date.replace(hour=23, minute=59, second=59, microsecond=999999)
        
        return start_date, end_date

    def get_ventas_del_mes(self) -> float:
        """
        Calcula el total de ventas del mes actual.
        
        :return: Monto total de ventas
        :rtype: float
        """
        start_date, end_date = self.get_fecha_inicio_fin_mes()
        query = """
        SELECT COALESCE(SUM(monto_total), 0) AS ventas_mes
        FROM Ventas
        WHERE fecha_venta BETWEEN :start_date AND :end_date
        """
        result = self.execute_query(query, {'start_date': start_date, 'end_date': end_date})
        return float(result.fetchone()[0])

    def get_producto_mas_vendido(self) -> str:
        """
        Obtiene el producto más vendido del mes actual.
        
        :return: Nombre del producto más vendido
        :rtype: str
        """
        start_date, end_date = self.get_fecha_inicio_fin_mes()
        query = """
        SELECT p.nombre_producto, SUM(vp.cantidad_producto) AS total_unidades
        FROM Venta_Producto vp
        JOIN Productos p ON vp.producto_id = p.producto_id
        JOIN Ventas v ON vp.venta_id = v.venta_id
        WHERE v.fecha_venta BETWEEN :start_date AND :end_date
        GROUP BY p.producto_id
        ORDER BY total_unidades DESC
        LIMIT 1
        """
        result = self.execute_query(query, {'start_date': start_date, 'end_date': end_date})
        row = result.fetchone()
        return row[0] if row else 'N/A'

    def get_total_unidades_vendidas(self) -> int:
        """
        Calcula el total de unidades vendidas en el mes actual.
        
        :return: Número total de unidades vendidas
        :rtype: int
        """
        start_date, end_date = self.get_fecha_inicio_fin_mes()
        query = """
        SELECT COALESCE(SUM(cantidad_total_unidades), 0) AS total_unidades
        FROM Ventas
        WHERE fecha_venta BETWEEN :start_date AND :end_date
        """
        result = self.execute_query(query, {'start_date': start_date, 'end_date': end_date})
        return int(result.fetchone()[0])
    
    def get_dashboard_data(self) -> Dict[str, Any]:
        """
        Obtiene métricas combinadas para el dashboard.
        
        :return: Diccionario conteniendo métricas del dashboard
        :rtype: Dict[str, Any]
        """
        return {
            'metrica': {
                'ventas_del_mes': self.get_ventas_del_mes(),
                'producto_mas_vendido': self.get_producto_mas_vendido(),
                'total_unidades_vendidas': self.get_total_unidades_vendidas()
            }
        }
    
    def insertar_producto(self, producto):
        query = """
            INSERT INTO Productos (nombre_producto, precio_compra, precio_venta, unidades_disponibles)
            VALUES (:nombre_producto, :precio_compra, :precio_venta, :unidades_disponibles)
        """
        try:
            result = self.execute_query(query, producto)
            return True
        except Exception as e:
            print(f"Error al insertar producto: {e}")
            return False

    def actualizar_producto(self, producto):
        query = """
            UPDATE Productos 
            SET nombre_producto = :nombre_producto,
                precio_compra = :precio_compra,
                precio_venta = :precio_venta,
                unidades_disponibles = :unidades_disponibles
            WHERE producto_id = :producto_id
        """
        try:
            result = self.execute_query(query, producto)
            return True
        except Exception as e:
            print(f"Error al actualizar producto: {e}")
            return False

    def eliminar_producto(self, producto_id):
        query = "DELETE FROM Productos WHERE producto_id = :producto_id"
        try:
            result = self.execute_query(query, {'producto_id': producto_id})
            return True
        except Exception as e:
            print(f"Error al eliminar producto: {e}")
            return False

    def generar_numero_comprobante(self, tipo_comprobante):
        """
        Genera un número de comprobante único basado en el tipo y la fecha actual.
        
        :param tipo_comprobante: Tipo de comprobante ('BOLETA' o 'FACTURA')
        :type tipo_comprobante: str
        :return: Número de comprobante único
        :rtype: str
        """
        fecha_actual = datetime.now()
        prefix = "B" if tipo_comprobante == "BOLETA" else "F"
        
        # Obtener el último número de serie para este tipo de comprobante
        query = """
        SELECT MAX(SUBSTRING_INDEX(numero_comprobante, '-', -1)) as ultimo_numero
        FROM Ventas 
        WHERE numero_comprobante LIKE :prefix
        """
        result = self.execute_query(query, {'prefix': f"{prefix}%"})
        row = result.fetchone()
        
        ultimo_numero = 0
        if row and row[0] is not None:  # Verificamos explícitamente si el valor es None
            try:
                ultimo_numero = int(row[0])
            except (ValueError, TypeError):
                # Si hay algún error al convertir a entero, comenzamos desde 0
                ultimo_numero = 0
        
        nuevo_numero = ultimo_numero + 1
        
        # Formato: B/F-YYYYMMDD-00001
        numero_comprobante = f"{prefix}-{fecha_actual.strftime('%Y%m%d')}-{nuevo_numero:05d}"
        
        return numero_comprobante

    def guardar_comprobante(self, datos):
        """
        Guarda un nuevo comprobante de venta y sus detalles.
        
        :param datos: Datos del comprobante a guardar
        :type datos: dict
        :return: Resultado de la operación
        :rtype: dict
        """
        try:
            # Iniciar transacción
            with self.pool.begin() as conn:
                # 1. Obtener o crear cliente
                cliente_id = None
                if datos.get('cliente'):
                    if datos['tipo_comprobante'] == 'FACTURA':
                        # Para facturas, buscar o crear cliente por RUC
                        query_cliente = """
                        SELECT cliente_id FROM Clientes WHERE ruc = :ruc LIMIT 1
                        """
                        result = conn.execute(sqlalchemy.text(query_cliente), 
                                            {'ruc': datos['cliente'].get('ruc')})
                        cliente_row = result.fetchone()
                        
                        if cliente_row:
                            cliente_id = cliente_row[0]
                        else:
                            # Crear nuevo cliente empresa
                            query_insert_cliente = """
                            INSERT INTO Clientes (nombre, ruc, tipo_cliente, ultima_compra)
                            VALUES (:nombre, :ruc, 'EMPRESA', :fecha)
                            """
                            result = conn.execute(sqlalchemy.text(query_insert_cliente), {
                                'nombre': datos['cliente'].get('nombre'),
                                'ruc': datos['cliente'].get('ruc'),
                                'fecha': datetime.now().date()
                            })
                            cliente_id = result.lastrowid
                    else:
                        # Para boletas, buscar o crear cliente por DNI
                        if datos['cliente'].get('dni'):
                            query_cliente = """
                            SELECT cliente_id FROM Clientes WHERE dni = :dni LIMIT 1
                            """
                            result = conn.execute(sqlalchemy.text(query_cliente), 
                                                {'dni': datos['cliente'].get('dni')})
                            cliente_row = result.fetchone()
                            
                            if cliente_row:
                                cliente_id = cliente_row[0]
                            else:
                                # Crear nuevo cliente persona
                                query_insert_cliente = """
                                INSERT INTO Clientes (nombre, dni, tipo_cliente, ultima_compra)
                                VALUES (:nombre, :dni, 'PERSONA', :fecha)
                                """
                                result = conn.execute(sqlalchemy.text(query_insert_cliente), {
                                    'nombre': datos['cliente'].get('nombre'),
                                    'dni': datos['cliente'].get('dni'),
                                    'fecha': datetime.now().date()
                                })
                                cliente_id = result.lastrowid
                
                # 2. Generar número de comprobante
                numero_comprobante = self.generar_numero_comprobante(datos['tipo_comprobante'])
                
                # 3. Insertar venta
                query_venta = """
                INSERT INTO Ventas (
                    fecha_venta, 
                    numero_comprobante, 
                    cliente_id, 
                    monto_total, 
                    cantidad_total_unidades,
                    url_comprobante
                ) VALUES (
                    :fecha_venta,
                    :numero_comprobante,
                    :cliente_id,
                    :monto_total,
                    :cantidad_total_unidades,
                    :url_comprobante
                )
                """
                
                total_unidades = sum(item.get('cantidad', 0) for item in datos.get('productos', []))
                
                result = conn.execute(sqlalchemy.text(query_venta), {
                    'fecha_venta': datetime.now().date(),
                    'numero_comprobante': numero_comprobante,
                    'cliente_id': cliente_id,
                    'monto_total': datos.get('total', 0),
                    'cantidad_total_unidades': total_unidades,
                    'url_comprobante': f"/comprobantes/{numero_comprobante}.pdf"
                })
                
                venta_id = result.lastrowid
                
                # 4. Insertar detalles de venta (productos)
                if datos.get('productos'):
                    for producto in datos['productos']:
                        query_detalle = """
                        INSERT INTO Venta_Producto (
                            venta_id,
                            producto_id,
                            cantidad_producto,
                            precio_venta
                        ) VALUES (
                            :venta_id,
                            :producto_id,
                            :cantidad_producto,
                            :precio_venta
                        )
                        """
                        
                        conn.execute(sqlalchemy.text(query_detalle), {
                            'venta_id': venta_id,
                            'producto_id': producto['id'],
                            'cantidad_producto': producto['cantidad'],
                            'precio_venta': producto['precio_unitario']
                        })
                        
                        # 5. Actualizar stock de productos
                        query_update_stock = """
                        UPDATE Productos
                        SET unidades_disponibles = unidades_disponibles - :cantidad
                        WHERE producto_id = :producto_id
                        """
                        
                        conn.execute(sqlalchemy.text(query_update_stock), {
                            'cantidad': producto['cantidad'],
                            'producto_id': producto['id']
                        })
                
                # Actualizar última compra del cliente
                if cliente_id:
                    query_update_cliente = """
                    UPDATE Clientes
                    SET ultima_compra = :fecha
                    WHERE cliente_id = :cliente_id
                    """
                    
                    conn.execute(sqlalchemy.text(query_update_cliente), {
                        'fecha': datetime.now().date(),
                        'cliente_id': cliente_id
                    })
                    
            return {'success': True, 'comprobante_id': venta_id, 'numero_comprobante': numero_comprobante}
            
        except Exception as e:
            print(f"Error al guardar comprobante: {e}")
            return {'success': False, 'mensaje': f"Error al guardar comprobante: {str(e)}"}

    def comprobante_emitido(self, datos):
        """
        Método de compatibilidad - redirige a guardar_comprobante
        """
        return self.guardar_comprobante(datos)

    def comprobante_emitido(self, datos):
        return None
    
    def close(self):
        """Cierra las conexiones de base de datos y libera el pool de conexiones."""
        if hasattr(self, 'pool'):
            self.pool.dispose()
        if hasattr(self, 'connector'):
            self.connector.close()

    def __del__(self):
        """Destructor para asegurar que las conexiones se cierren."""
        try:
            self.close()
        except:
            pass