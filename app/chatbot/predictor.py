from sklearn.linear_model import LinearRegression
import numpy as np

class TrendPredictor:
    def __init__(self):
        self.model = LinearRegression()
    
    def predict_sales_next_month(self, sales_data):
        if len(sales_data) < 3:
            return "No hay suficientes datos históricos para hacer una predicción confiable."

        # Preparar datos para entrenamiento
        X = np.array(range(1, len(sales_data) + 1)).reshape(-1, 1)
        y = np.array([data[1] for data in sales_data])

        # Entrenar el modelo
        self.model.fit(X, y)

        # Coeficiente de pendiente (tendencia) y ordenada al origen
        trend_slope = self.model.coef_[0]
        intercept = self.model.intercept_

        # Predicción para el siguiente mes
        next_month = np.array([[len(sales_data) + 1]])
        prediction = self.model.predict(next_month)[0]

        # Evaluación de la tendencia
        trend_description = "creciente" if trend_slope > 0 else "decreciente" if trend_slope < 0 else "estable"
        
        return (
            f"La proyección de ventas para el próximo mes es aproximadamente {prediction:.2f} unidades.\n"
            f"Actualmente se observa una tendencia {trend_description} con una pendiente de {trend_slope:.2f}. "
        )
