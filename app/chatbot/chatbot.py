# api_key='AIzaSyBZlGNBidxc5m4iUlL1pUGGp6zSg0jQbps'

import sys
import os
from datetime import date, timedelta
import google.generativeai as genai
from app.chatbot.predictor import TrendPredictor
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '../..')))
from app.company.db_empresa import DBEmpresa

class ChatProcessor:
    def __init__(self):
        # Configuración de API y modelo generativo
        self.trend_predictor = TrendPredictor()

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

        # Mapeo de intenciones a vistas
        self.intent_view_mapping = {
            'sales': 'VistaVentasMensuales',
            'sales_details': 'VistaDetallesVentas',
            'sales_trends': 'VistaTendenciasVentas',
            'inventory': 'VistaInventario',
            'customer_analysis': 'VistaClientesFrecuentes',
            'customer_distribution': 'VistaDistribucionClientes'
        }

    def process_message(self, user_message, company_id, context=None):
        try:
            # Clasificar mensaje y obtener vista relevante
            view, start_date, end_date, columns = self.classify_message(user_message)
            
            # Si se requiere consulta de datos
            if view != "None":
                data = self.get_view_data(view, start_date, end_date, columns, company_id)

                # Manejar proyecciones de ventas
                if view == "VistaTendenciasVentas":
                    sales_data = [(row["mes_venta"], row["ingreso_mes"]) for row in data.get("datos", [])]
                    prediction = self.trend_predictor.predict_sales_next_month(sales_data)
                    return prediction
                
                full_prompt = f"{user_message}\n\nDatos recuperados:\n{data}"
            else:
                full_prompt = user_message

            # Generar respuesta
            response = self._generate_response(full_prompt, context)
            
            return response

        except Exception as e:
            return f"Error procesando mensaje: {str(e)}"

    def classify_message(self, user_message):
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
        
        return view, start_date, end_date, columns

    def _determine_intent(self, message):
        prompt = f"""
        Clasifica el siguiente mensaje en una de las siguientes categorías:
        - 'sales': Consultas generales sobre ventas.
        - 'sales_details': Detalles específicos sobre productos o clientes en ventas.
        - 'sales_trends': Preguntas sobre proyecciones, predicciones o tendencias de ventas.
        - 'inventory': Consultas sobre inventario o stock.
        - 'customer_analysis': Análisis de clientes frecuentes o patrones de compra.
        - 'customer_distribution': Preguntas sobre tipos o categorías de clientes.
        
        Mensaje: "{message}"
        
        Devuelve solo una categoría de las mencionadas, sin explicaciones.
        """
        
        # Generación de respuesta usando tu modelo generativo
        response = self.model.start_chat().send_message(prompt)
        
        return response.text.strip()

    def _extract_date_range(self, message):
        today = date.today()
        
        if 'este mes' in message.lower():
            return today.replace(day=1), today
        
        if 'última semana' in message.lower():
            return today - timedelta(days=7), today
        
        return today.replace(day=1), today

    def get_view_data(self, view, start_date, end_date, columns, company_id):
        # Construcción de consulta dinámica
        query = f"""
        SELECT {columns}
        FROM {view}
        WHERE 1=1
        """
        
        # Aplicar filtro de fechas solo si no es VistaTendenciasVentas
        if view != "VistaTendenciasVentas" and 'mes_venta' in columns:
            query += f' AND mes_venta BETWEEN "{start_date.strftime("%Y-%m")}" AND "{end_date.strftime("%Y-%m")}"'

        # Ejecutar consulta
        empresa_db = DBEmpresa(company_id)
        result = empresa_db.execute_query(query)

        # Convertir resultado a lista de diccionarios
        return {'datos': [dict(row._mapping) for row in result]}

    def _generate_response(self, prompt, context=None):
        # Configurar sesión de chat
        chat_session = self.model.start_chat(history=[
            {
                "role": "user",
                "parts": ["""
                Eres un asistente empresarial inteligente que:
                - Analiza datos de manera concisa y clara
                - Proporciona insights significativos
                - Evita explicaciones técnicas innecesarias
                - Destaca patrones y tendencias clave
                - Responde de forma directa y profesional
                """]
            }
        ])

        # Agregar contexto histórico si existe
        if context:
            for entry in context:
                chat_session.history.append(entry)

        # Generar respuesta
        response = chat_session.send_message(prompt)
        return response.text.strip()