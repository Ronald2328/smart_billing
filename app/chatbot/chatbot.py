import sys
import os
from datetime import date, timedelta
import google.generativeai as genai
from app.chatbot.predictor import TrendPredictor
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '../..')))
from app.company.db_empresa import DBEmpresa

class ChatProcessor:
    def __init__(self, max_context_length):
        self.trend_predictor = TrendPredictor() # Inicializar predictor de tendencias
        self.max_context_length = max_context_length # Longitud máxima del historial de conversación

        genai.configure(api_key='AIzaSyBZlGNBidxc5m4iUlL1pUGGp6zSg0jQbps')
        
        # Configuración de generación de texto
        generation_config = {
            "temperature": 0.5,  
            "top_p": 0.9,
            "top_k": 50, 
            "max_output_tokens": 500, 
            "response_mime_type": "text/plain"
        }

        # Inicializar modelo generativo
        self.model = genai.GenerativeModel(
            model_name="gemini-pro",
            generation_config=generation_config
        )

        # Mapeo de intenciones a vistas
        self.intent_view_mapping = {
            'sales': 'VistaVentasMensuales',
            'sales_details': 'VistaDetallesVentas',
            'sales_trends': 'VistaTendenciasVentas',
            'inventory': 'VistaInventario',
            'customer_analysis': 'VistaClientesFrecuentes',
            'customer_distribution': 'VistaDistribucionClientes'
        }

    def initialize_chat_session(self, conversation_history=None):
        """Inicializa una nueva sesión de chat con el modelo generativo."""

        system_message = {
            "role": "user",
            "parts": ["Eres un asistente empresarial inteligente que:\n" +
                     "- Analiza datos de manera concisa y clara\n" +
                     "- Proporciona insights significativos\n" +
                     "- Evita explicaciones técnicas innecesarias\n" +
                     "- Destaca patrones y tendencias clave\n" +
                     "- Responde de forma directa y profesional\n" +
                     "- Mantiene contexto de la conversación"]
        }
        
        # Validar historial de conversación

        history = [system_message]
        if conversation_history:
            history.extend(
                [msg for msg in conversation_history if msg.get('role') in ['user', 'model'] and msg.get('parts')]
            )
        
        self.chat_session = self.model.start_chat(history=history)
        return self.chat_session

    def process_message(self, user_message, company_id, conversation_history=None):
        """Procesa un mensaje del usuario y devuelve una respuesta generada por el modelo."""
        
        try:
            # Inicializar historial de conversación si no existe
            if conversation_history is None:
                conversation_history = []

            # Inicializar sesión de chat con el modelo
            self.initialize_chat_session(conversation_history)

            # Clasificar mensaje y obtener datos de la vista
            intent, view, start_date, end_date, columns = self.classify_message(user_message)
            
            # Obtener datos de la vista y generar respuesta
            if intent == "out_of_scope":
                response = "Lo siento, solo puedo responder preguntas relacionadas con tu empresa."
            elif view != "None":
                data = self.get_view_data(view, start_date, end_date, columns, company_id)
                
                # Generar respuesta basada en la vista
                if view == "VistaTendenciasVentas":
                    sales_data = [(row["mes_venta"], row["ingreso_mes"]) for row in data.get("datos", [])]
                    response = self.trend_predictor.predict_sales_next_month(sales_data)
                else:
                    full_prompt = f"{user_message}\n\nDatos recuperados:\n{data}"
                    response = self.chat_session.send_message(full_prompt).text.strip()
            else:
                response = self.chat_session.send_message(user_message).text.strip()
            
            # Crear nuevos mensajes para el historial
            new_messages = [
                {"role": "user", "parts": [user_message]},
                {"role": "model", "parts": [response]}
            ]
            
            # Actualizar historial de conversación
            conversation_history.extend(new_messages)
            if len(conversation_history) > self.max_context_length * 2:
                conversation_history = conversation_history[-self.max_context_length * 2:]

            return response, conversation_history

        except Exception as e:
            import traceback
            print(f"Error details: {traceback.format_exc()}")
            return f"Error procesando mensaje: {str(e)}", conversation_history

    def classify_message(self, user_message):
        """Clasifica un mensaje del usuario en una categoría de consulta."""

        # Detectar intención y mapear a vista
        intent = self._determine_intent(user_message)
        start_date, end_date = self._extract_date_range(user_message)
        view = self.intent_view_mapping.get(intent, "None")
        
        # Definir columnas según la vista
        columns_mapping = {
            'VistaVentasMensuales': 'mes_venta,total_ventas,monto_total_ventas,total_unidades_vendidas',
            'VistaDetallesVentas': 'fecha_venta,nombre_cliente,nombre_producto,cantidad_producto,precio_venta',
            'VistaTendenciasVentas': 'mes_venta,ventas_mes,ingreso_mes',
            'VistaInventario': 'nombre_producto,precio_venta,unidades_disponibles',
            'VistaClientesFrecuentes': 'nombre,total_ventas,monto_gastado',
            'VistaDistribucionClientes': 'tipo_cliente,cantidad_clientes'
        }
        
        columns = columns_mapping.get(view, "*")
        return intent, view, start_date, end_date, columns

    def _determine_intent(self, message):
        """Determina la intención del mensaje del usuario."""

        prompt = f"""
        Clasifica este mensaje: "{message}"
        
        - Si la pregunta no está relacionada con la empresa, responde 'out_of_scope'.  
        - Si la pregunta es sobre ventas generales, totales o ingresos globales, responde 'sales'.  
        - Si la pregunta es sobre ventas específicas por producto o cliente, responde 'sales_details'.  
        - Si la pregunta es sobre predicciones, tendencias o evolución de ventas, responde 'sales_trends'.  
        - Si la pregunta es sobre stock, inventario o disponibilidad de productos, responde 'inventory'.  
        - Si la pregunta es sobre patrones de compra o clientes frecuentes, responde 'customer_analysis'.  
        - Si la pregunta es sobre tipos de cliente o segmentación, responde 'customer_distribution'.  
        
        Responde solo con una categoría.
        """
        
        try:
            response = self.model.start_chat().send_message(prompt)
            intent = response.text.strip().lower()
            return intent if intent in self.intent_view_mapping or intent == 'out_of_scope' else 'sales'
        except Exception as e:
            print(f"Error en clasificación: {str(e)}")
            return 'sales'
    
    def _fallback_intent_classification(self, message):
        """Clasificación por palabras clave."""

        message = message.lower()
        
        keywords = {
            'sales_trends': ['tendencia', 'predicción', 'futuro', 'proyección'],
            'sales_details': ['detalle', 'específico', 'producto', 'factura'],
            'inventory': ['stock', 'inventario', 'disponible', 'existencias'],
            'customer_analysis': ['frecuente', 'mejor cliente', 'patrón'],
            'customer_distribution': ['tipo cliente', 'segmento', 'categoría'],
            'sales': ['venta', 'ingreso', 'total']
        }
        
        for intent, words in keywords.items():
            if any(word in message for word in words):
                return intent
                
        return 'sales'

    def _extract_date_range(self, message):
        """Extrae un rango de fechas basado en el mensaje del usuario."""
        today = date.today()
        
        if 'este mes' in message.lower():
            return today.replace(day=1), today
        
        if 'última semana' in message.lower():
            return today - timedelta(days=7), today
        
        return today.replace(day=1), today

    def get_view_data(self, view, start_date, end_date, columns, company_id):
        """Obtiene los datos de una vista de la base de datos de la empresa."""

        # Construcción de consulta dinámica
        query = f"SELECT {columns} FROM {view} WHERE 1=1"
        
        # Aplicar filtro de fechas solo si no es VistaTendenciasVentas
        if view != "VistaTendenciasVentas" and 'mes_venta' in columns:
            query += f' AND mes_venta BETWEEN "{start_date.strftime("%Y-%m")}" AND "{end_date.strftime("%Y-%m")}"'

        # Ejecutar consulta
        empresa_db = DBEmpresa(company_id)
        result = empresa_db.execute_query(query)

        # Convertir resultado a lista de diccionarios
        return {'datos': [dict(row._mapping) for row in result]}