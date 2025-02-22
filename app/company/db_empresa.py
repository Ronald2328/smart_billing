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

    def get_ruc(self) -> str:
        """
        Obtiene el RUC de la empresa desde la configuración.
        
        :return: Número de RUC de la empresa
        """
        return self.config.get('RUC')
    
    def get_nombre(self) -> str:
        """
        Obtiene el nombre de la empresa desde la configuración.
        
        :return: Nombre de la empresa
        """
        return self.config.get('Nombre_Empresa')
    
    def get_direccion(self) -> str:
        """
        Obtiene la dirección de la empresa desde la configuración.
        
        :return: Dirección de la empresa
        """
        return self.config.get('Direccion_Empresa')
    
    def get_telefono(self) -> str:
        """
        Obtiene el teléfono de la empresa desde la configuración.
        
        :return: Número de teléfono de la empresa
        """
        return self.config.get('Telefono_Empresa')
    
    def get_email(self) -> str:
        """
        Obtiene el correo electrónico de la empresa desde la configuración.
        
        :return: Dirección de correo electrónico de la empresa
        """
        return self.config.get('Email_Empresa')

    def getconn(self) -> pymysql.connections.Connection:
        """
        Crea una nueva conexión a la base de datos.
        
        :return: Objeto de conexión a la base de datos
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
        :param params: Parámetros de la consulta
        :return: Resultado de la consulta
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
        :return: Fila con valores Decimal convertidos a float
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
    
    def get_cliente_por_id(self, cliente_id: int) -> Dict[str, Any]:
        """
        Recupera un cliente por su ID.
        
        :param cliente_id: ID del cliente a buscar
        :return: Diccionario con los datos del cliente
        """
        query = "SELECT * FROM Clientes WHERE cliente_id = :cliente_id"
        try:
            result = self.execute_query(query, {'cliente_id': cliente_id})
            return {'cliente': self.convert_decimal_to_float(dict(result.fetchone()._mapping))}
        except Exception as e:
            print(f"Error retrieving client: {e}")
            return {}

    def get_productos(self) -> Dict[str, Any]:
        """
        Recupera todos los registros de productos.
        
        :return: Diccionario conteniendo registros de productos
        """
        query = "SELECT * FROM Productos WHERE activo = 1"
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
        :param end_date: Filtro de fecha final
        :param comprobante: Filtro de número de comprobante
        :return: Diccionario conteniendo relaciones venta-producto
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
        """
        return {
            'metrica': {
                'ventas_del_mes': self.get_ventas_del_mes(),
                'producto_mas_vendido': self.get_producto_mas_vendido(),
                'total_unidades_vendidas': self.get_total_unidades_vendidas()
            }
        }
    
    def insertar_producto(self, producto):
        """
        Inserta un nuevo producto en la base de datos.

        :param producto: Datos del producto a insertar
        """
        query = """
            INSERT INTO Productos (nombre_producto, precio_compra, precio_venta, unidades_disponibles, activo)
            VALUES (:nombre_producto, :precio_compra, :precio_venta, :unidades_disponibles, TRUE)
        """
        try:
            result = self.execute_query(query, producto)
            return True
        except Exception as e:
            print(f"Error al insertar producto: {e}")
            return False

    def actualizar_producto(self, producto):
        """
        Actualiza un producto existente en la base de datos.
        
        :param producto: Datos del producto a actualizar
        """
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
        """
        Marca un producto como inactivo en lugar de eliminarlo.

        :param producto_id: ID del producto a desactivar
        """
        query = "UPDATE Productos SET activo = FALSE WHERE producto_id = :producto_id"
        try:
            self.execute_query(query, {'producto_id': producto_id})
            return True
        except Exception as e:
            print(f"Error al desactivar producto: {e}")
            return False

    def generar_numero_comprobante(self, tipo_comprobante):
        """
        Genera un número de comprobante único basado en el tipo y la fecha actual.
        
        :param tipo_comprobante: Tipo de comprobante ('BOLETA' o 'FACTURA')
        :return: Número de comprobante único
        """
        fecha_actual = datetime.now()
        prefix = "B" if tipo_comprobante == "BOLETA" else "F"
        
        # Consultar el último número de comprobante
        query = """
        SELECT MAX(SUBSTRING_INDEX(numero_comprobante, '-', -1)) as ultimo_numero
        FROM Ventas 
        WHERE numero_comprobante LIKE :prefix
        """
        result = self.execute_query(query, {'prefix': f"{prefix}%"})
        row = result.fetchone()
        
        ultimo_numero = 0
        if row and row[0] is not None:
            try:
                ultimo_numero = int(row[0])
            except (ValueError, TypeError):
                ultimo_numero = 0
        
        nuevo_numero = ultimo_numero + 1
        
        # Formato: B/F-YYYYMMDD-00001
        numero_comprobante = f"{prefix}-{fecha_actual.strftime('%Y%m%d')}-{nuevo_numero:05d}"
        return numero_comprobante

    def guardar_venta(self, datos):
        try:
            # Agregar o buscar cliente
            cliente_id = self.agregar_cliente(
                dni=datos.get('cliente', {}).get('numero_documento'),
                nombre=datos.get('cliente', {}).get('nombre')
            )

            # Generar número de comprobante
            numero_comprobante = self.generar_numero_comprobante(datos['tipo_comprobante'])

            # Insertar la venta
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

            result = self.execute_query(query_venta, {
                'fecha_venta': datetime.now().date(),
                'numero_comprobante': numero_comprobante,
                'cliente_id': cliente_id,
                'monto_total': datos.get('total', 0),
                'cantidad_total_unidades': total_unidades,
                'url_comprobante': f"/comprobantes/{numero_comprobante}.pdf"
            })

            venta_id = result.lastrowid

            # Actualizar el total de compras del cliente
            self.actualizar_total_compras(cliente_id)

            return venta_id

        except Exception as e:
            print(f"Error al guardar la venta: {e}")
            raise

    def actualizar_total_compras(self, cliente_id: int):
        """
        Incrementa el total de compras de un cliente y actualiza su tipo.

        :param cliente_id: ID del cliente
        """
        try:
            # Incrementar el total de compras
            query_incremento = """
            UPDATE Clientes
            SET total_compras = total_compras + 1, ultima_compra = :ultima_compra
            WHERE cliente_id = :cliente_id
            """
            self.execute_query(query_incremento, {
                'ultima_compra': datetime.now().date(),
                'cliente_id': cliente_id
            })

            # Actualizar el tipo de cliente
            self.actualizar_tipo_cliente(cliente_id)

        except Exception as e:
            print(f"Error al actualizar el total de compras: {e}")
            raise

    def guardar_detalle_venta(self, venta_id, productos):
        """
        Guarda los detalles de la venta en la tabla `Venta_Producto`.
        
        :param venta_id: ID de la venta asociada
        :param productos: Lista de productos vendidos
        """
        try:
            # Insertar los detalles de la venta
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
            
            for producto in productos:
                self.execute_query(query_detalle, {
                    'venta_id': venta_id,
                    'producto_id': producto['id'],
                    'cantidad_producto': producto['cantidad'],
                    'precio_venta': producto['precio_unitario']
                })
                
                # Actualizar el stock del producto
                self.actualizar_stock(producto['id'], producto['cantidad'])
        
        except Exception as e:
            print(f"Error al guardar los detalles de la venta: {e}")
            raise

    def actualizar_stock(self, producto_id, cantidad_vendida):
        """
        Actualiza el stock de un producto después de una venta.

        :param producto_id: ID del producto vendido
        :param cantidad_vendida: Cantidad vendida
        """
        try:
            query = """
            UPDATE Productos
            SET unidades_disponibles = unidades_disponibles - :cantidad
            WHERE producto_id = :producto_id
            """
            self.execute_query(query, {
                'cantidad': cantidad_vendida,
                'producto_id': producto_id
            })
        
        except Exception as e:
            print(f"Error al actualizar el stock del producto {producto_id}: {e}")
            raise

    def agregar_cliente(self, dni: Optional[str], nombre: Optional[str]) -> int:
        """
        Agrega un cliente a la base de datos. Si el DNI o el nombre son nulos,
        agrupa al cliente como uno solo en lugar de crear múltiples registros.

        :param dni: Documento de identificación del cliente (puede ser None)
        :param nombre: Nombre del cliente (puede ser None)
        :return: ID del cliente agregado o encontrado
        """
        try:
            # Consultar si ya existe un cliente con el mismo DNI o nombre
            query_busqueda = """
            SELECT cliente_id 
            FROM Clientes 
            WHERE (:dni IS NULL OR dni = :dni) AND (:nombre IS NULL OR nombre = :nombre)
            """
            result = self.execute_query(query_busqueda, {'dni': dni, 'nombre': nombre})
            cliente_existente = result.fetchone()

            if cliente_existente:
                # Si el cliente ya existe, retornar su ID
                return cliente_existente[0]

            # Si no existe, insertar un nuevo cliente
            query_insercion = """
            INSERT INTO Clientes (dni, nombre, tipo_cliente, ultima_compra, total_compras)
            VALUES (:dni, :nombre, 'ocasional', :ultima_compra, 0)
            """
            result = self.execute_query(query_insercion, {
                'dni': dni,
                'nombre': nombre,
                'ultima_compra': datetime.now().date()
            })

            # Retornar el ID del cliente recién insertado
            return result.lastrowid

        except Exception as e:
            print(f"Error al agregar el cliente: {e}")
            raise

    def actualizar_tipo_cliente(self, cliente_id: int):
        """
        Actualiza el tipo de cliente basado en la cantidad total de compras.

        :param cliente_id: ID del cliente a actualizar
        """
        try:
            # Obtener el total de compras del cliente
            query_total_compras = """
            SELECT total_compras 
            FROM Clientes 
            WHERE cliente_id = :cliente_id
            """
            result = self.execute_query(query_total_compras, {'cliente_id': cliente_id})
            total_compras = result.fetchone()[0]

            # Determinar el nuevo tipo de cliente
            if total_compras >= 10:
                nuevo_tipo = 'premium'
            elif total_compras >= 5:
                nuevo_tipo = 'regular'
            else:
                nuevo_tipo = 'ocasional'

            # Actualizar el tipo de cliente
            query_actualizacion = """
            UPDATE Clientes
            SET tipo_cliente = :tipo_cliente
            WHERE cliente_id = :cliente_id
            """
            self.execute_query(query_actualizacion, {
                'tipo_cliente': nuevo_tipo,
                'cliente_id': cliente_id
            })

        except Exception as e:
            print(f"Error al actualizar el tipo de cliente: {e}")
            raise

    def comprobante_emitido(self, datos):
        """
        Procesa el comprobante emitido, guarda la venta y sus detalles.
        
        :param datos: Datos del comprobante a procesar
        :type datos: dict
        :return: Resultado de la operación
        :rtype: dict
        """
        try:
            # Paso 1: Guardar la venta
            venta_id = self.guardar_venta(datos)
            
            # Paso 2: Guardar los detalles de la venta
            self.guardar_detalle_venta(venta_id, datos.get('productos', []))
            
            # Retornar éxito
            return {
                'success': True,
                'mensaje': 'Comprobante emitido correctamente',
                'venta_id': venta_id
            }
        
        except Exception as e:
            return {
                'success': False,
                'mensaje': f"Error al emitir el comprobante: {str(e)}"
            }
    
    def get_VistaDetallesVentas(self, venta_id: int) -> Dict[str, Any]:
        """
        Obtiene los detalles de una venta específica.
        
        :param venta_id: ID de la venta a consultar
        :return: Diccionario con los detalles de la venta
        """
        query ="SELECT * FROM VistaDetallesVentas WHERE venta_id = :venta_id"
        try:
            result = self.execute_query(query, {'venta_id': venta_id})
            return {'detalles_venta': [self.convert_decimal_to_float(dict(row._mapping)) for row in result]}
        except Exception as e:
            print(f"Error al obtener los detalles de la venta: {e}")
            return {}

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