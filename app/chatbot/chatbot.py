import sys
import os
from datetime import date, timedelta
import google.generativeai as genai
from app.chatbot.predictor import TrendPredictor
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '../..')))
from app.company.db_empresa import DBEmpresa

class ChatProcessor:
    def __init__(self, max_context_length):
        self.trend_predictor = TrendPredictor()
        self.max_context_length = max_context_length

        genai.configure(api_key='AIzaSyBZlGNBidxc5m4iUlL1pUGGp6zSg0jQbps')
        
        generation_config = {
            "temperature": 0.5,  
            "top_p": 0.9,
            "top_k": 50, 
            "max_output_tokens": 500, 
            "response_mime_type": "text/plain"
        }

        self.model = genai.GenerativeModel(
            model_name="gemini-pro",
            generation_config=generation_config
        )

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

        history = [system_message]
        if conversation_history:
            history.extend(
                [msg for msg in conversation_history if msg.get('role') in ['user', 'model'] and msg.get('parts')]
            )
        
        self.chat_session = self.model.start_chat(history=history)
        return self.chat_session

    def process_message(self, user_message, company_id, conversation_history=None):
        try:
            if conversation_history is None:
                conversation_history = []

            self.initialize_chat_session(conversation_history)
            
            intents, views, start_date, end_date = self.classify_message(user_message)

            if "out_of_scope" in intents:
                response = "Lo siento, solo puedo responder preguntas relacionadas con tu empresa."
            else:
                data = self.get_view_data(views, start_date, end_date, company_id)

                # Generar un resumen de los datos obtenidos
                summary = self.summarize_data(data, user_message)

                # Enviar al modelo generativo
                response = self.chat_session.send_message(summary).text
            
            conversation_history.extend([
                {"role": "user", "parts": [user_message]},
                {"role": "model", "parts": [response]}
            ])

            if len(conversation_history) > self.max_context_length * 2:
                conversation_history = conversation_history[-self.max_context_length * 2:]

            return response, conversation_history
        
        except Exception as e:
            import traceback
            print(f"Error details: {traceback.format_exc()}")
            return f"Error procesando mensaje: {str(e)}", conversation_history
        
    def summarize_data(self, data, user_message):
        """Convierte los datos obtenidos en una descripción para el LLM."""
        
        summary = "Aquí están los datos relevantes:\n"
        
        for view, content in data.items():
            datos = content.get('datos', [])
            if not datos:
                summary += f"- No se encontraron datos para {view}.\n"
                continue

            # Mostrar solo los primeros 3 registros como ejemplo
            summary += f"- Datos de {view} (primeros 3 registros):\n"
            for row in datos[:3]:
                summary += f"  {row}\n"

        prompt = f"""
        Usuario: {user_message}
        Datos: {summary}
        
        Genera una respuesta concisa explicando los datos encontrados de forma clara y profesional.
        """
        
        return prompt

    def classify_message(self, user_message):
        prompt = f"""
        Clasifica este mensaje: "{user_message}"
        
        - Si la pregunta no está relacionada con la empresa, responde solo 'out_of_scope'.
        - Si la pregunta es sobre ventas generales, totales o ingresos globales, incluye 'sales'.
        - Si la pregunta es sobre ventas específicas por producto o cliente, incluye 'sales_details'.
        - Si la pregunta es sobre predicciones, tendencias o evolución de ventas, incluye 'sales_trends'.
        - Si la pregunta es sobre stock, inventario o disponibilidad de productos, incluye 'inventory'.
        - Si la pregunta es sobre patrones de compra o clientes frecuentes, incluye 'customer_analysis'.
        - Si la pregunta es sobre tipos de cliente o segmentación, incluye 'customer_distribution'.
        
        Devuelve una lista separada por comas si hay múltiples categorías.
        """
        
        try:
            response = self.model.start_chat().send_message(prompt)
            intents = [intent.strip().lower() for intent in response.text.split(',')]
            
            valid_intents = [i for i in intents if i in self.intent_view_mapping]
            if not valid_intents:
                valid_intents.append("out_of_scope")

            views = [self.intent_view_mapping[intent] for intent in valid_intents if intent in self.intent_view_mapping]
            start_date, end_date = self._extract_date_range(user_message)
            return valid_intents, views, start_date, end_date
        except Exception as e:
            print(f"Error en clasificación: {str(e)}")
            return ['sales'], [self.intent_view_mapping['sales']], date.today().replace(day=1), date.today()

    def _extract_date_range(self, message):
        today = date.today()
        if 'este mes' in message.lower():
            return today.replace(day=1), today
        if 'última semana' in message.lower():
            return today - timedelta(days=7), today
        return today.replace(day=1), today

    def get_view_data(self, views, start_date, end_date, company_id):

        fecha_columnas = {
            'VistaVentasMensuales': 'mes_venta',
            'VistaDetallesVentas': 'fecha_venta',
            'VistaTendenciasVentas': None,
            'VistaInventario': None,
            'VistaClientesFrecuentes': None,
            'VistaDistribucionClientes': None
        }

        empresa_db = DBEmpresa(company_id)
        data_results = {}
        
        for view in views:
            query = f"SELECT * FROM {view} WHERE 1=1"
            fecha_columna = fecha_columnas.get(view)
            
            if fecha_columna != None and start_date and end_date:
                query += f' AND {fecha_columna} BETWEEN "{start_date.strftime("%Y-%m-%d")}" AND "{end_date.strftime("%Y-%m-%d")}"'
            
            result = empresa_db.execute_query(query)
            data_results[view] = {'datos': [dict(row._mapping) for row in result]}
        
        return data_results

