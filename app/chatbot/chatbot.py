import google.generativeai as genai
from . import GOOGLE_API_KEY

class ChatProcessor:
    def __init__(self):
        # Configurar la clave API
        genai.configure(api_key=GOOGLE_API_KEY)
        
        # Configuración del modelo de generación
        generation_config = {
            "temperature": 0.7,  
            "top_p": 0.9,
            "top_k": 50, 
            "max_output_tokens": 500, 
            "response_mime_type": "text/plain"
        }

        # Crear el modelo generativo con la configuración anterior
        self.model = genai.GenerativeModel(
            model_name="gemini-2.0-flash-exp",
            generation_config=generation_config
        )

    def process_message(self, user_message, context=None):
        try:
            # Crear una nueva sesión de chat, comenzando con una introducción sobre el rol
            chat_session = self.model.start_chat(
                history=[
                    {
                        "role": "user", 
                        "parts": [
                            "Eres un asistente empresarial útil especializado en gestión de negocios, "
                            "ayudando con tareas como planificación, estrategia y optimización de procesos."
                        ]
                    }
                ]
            )

            # Agregar contexto adicional a la sesión de chat si se proporciona
            if context:
                for entry in context:
                    chat_session.history.append(entry)

            # Enviar el mensaje del usuario al modelo generativo
            response = chat_session.send_message(user_message)

            # Extraer y devolver el texto de la respuesta, quitando cualquier espacio extra
            return response.text.strip()

        except Exception as e:
            # En caso de error, devolver el mensaje de error correspondiente
            return f"Error al procesar el mensaje: {str(e)}"
