# ==========================================
# API REST EN FLASK - PREDICCIÓN DE PRECIOS
# ==========================================

import os
import logging
import joblib
import pandas as pd
from flask import Flask, request, jsonify

# Configurar logs de la API
os.makedirs("logs", exist_ok=True)
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s",
    handlers=[
        logging.FileHandler("logs/api_flask.log", encoding="utf-8"),
        logging.StreamHandler()
    ]
)

app = Flask(__name__)

# Rutas de archivos requeridos
RUTA_MODELO = "models/modelo_viviendas.pkl"
RUTA_DATOS = "data/viviendas_limpias.csv"
RUTA_METRICAS = "models/metricas_modelos.csv"

# Cargar el modelo entrenado al iniciar la aplicación
modelo_viviendas = joblib.load(RUTA_MODELO)
logging.info(f"Modelo cargado correctamente desde: {RUTA_MODELO}")

# Campos obligatorios para realizar una predicción
CAMPOS_REQUERIDOS = [
    "zona",
    "tipo_propiedad",
    "habitaciones",
    "banos",
    "metros_cuadrados",
    "antiguedad_anios",
    "parqueos",
    "estado_propiedad"
]


@app.route("/health", methods=["GET"])
def health():
    """Verifica que la API y el modelo estén disponibles."""
    return jsonify({
        "estado": "activo",
        "servicio": "API Predicción de Precios de Viviendas",
        "modelo_cargado": modelo_viviendas is not None
    }), 200


@app.route("/summary", methods=["GET"])
def summary():
    """Devuelve estadísticas generales del dataset procesado y métricas del modelo."""
    try:
        viviendas_df = pd.read_csv(RUTA_DATOS)
        metricas_df = pd.read_csv(RUTA_METRICAS)

        resumen = {
            "total_viviendas": int(len(viviendas_df)),
            "precio_promedio_dop": round(float(viviendas_df["precio_dop"].mean()), 2),
            "precio_mediano_dop": round(float(viviendas_df["precio_dop"].median()), 2),
            "precio_m2_promedio_dop": round(float(viviendas_df["precio_por_m2"].mean()), 2),
            "superficie_promedio_m2": round(float(viviendas_df["metros_cuadrados"].mean()), 2),
            "zonas_disponibles": sorted(viviendas_df["zona"].unique().tolist()),
            "tipos_propiedad": sorted(viviendas_df["tipo_propiedad"].unique().tolist()),
            "evaluacion_modelos": metricas_df.to_dict(orient="records")
        }
        return jsonify(resumen), 200

    except Exception as error:
        logging.error(f"Error en /summary: {error}")
        return jsonify({"error": f"No se pudo generar el resumen: {str(error)}"}), 500


@app.route("/predict", methods=["POST"])
def predict():
    """Recibe características de una vivienda en JSON y devuelve el precio estimado."""
    try:
        datos_entrada = request.get_json(silent=True)

        if not datos_entrada:
            return jsonify({"error": "Debe enviar un cuerpo JSON válido."}), 400

        # Validar que no falten campos obligatorios
        campos_faltantes = [campo for campo in CAMPOS_REQUERIDOS if campo not in datos_entrada]
        if campos_faltantes:
            return jsonify({
                "error": "Faltan campos obligatorios en el JSON.",
                "campos_faltantes": campos_faltantes
            }), 400

        # Validar valores positivos en metros cuadrados y habitaciones
        if float(datos_entrada["metros_cuadrados"]) <= 0 or float(datos_entrada["habitaciones"]) <= 0:
            return jsonify({
                "error": "Los campos 'metros_cuadrados' y 'habitaciones' deben ser mayores a cero."
            }), 400

        # Convertir entrada a DataFrame con el orden exacto esperado por el pipeline
        entrada_df = pd.DataFrame([{
            "habitaciones": float(datos_entrada["habitaciones"]),
            "banos": int(datos_entrada["banos"]),
            "metros_cuadrados": float(datos_entrada["metros_cuadrados"]),
            "antiguedad_anios": int(datos_entrada["antiguedad_anios"]),
            "parqueos": int(datos_entrada["parqueos"]),
            "zona": str(datos_entrada["zona"]),
            "tipo_propiedad": str(datos_entrada["tipo_propiedad"]),
            "estado_propiedad": str(datos_entrada["estado_propiedad"])
        }])

        # Realizar predicción
        prediccion = float(modelo_viviendas.predict(entrada_df)[0])
        precio_estimado = round(prediccion, 2)
        precio_m2_estimado = round(precio_estimado / float(datos_entrada["metros_cuadrados"]), 2)

        logging.info(f"Predicción generada: RD${precio_estimado:,.2f} para {datos_entrada}")

        return jsonify({
            "precio_estimado": precio_estimado,
            "precio_estimado_millones": round(precio_estimado / 1_000_000, 2),
            "precio_por_m2_estimado": precio_m2_estimado,
            "moneda": "DOP",
            "datos_recibidos": datos_entrada
        }), 200

    except Exception as error:
        logging.error(f"Error en /predict: {error}")
        return jsonify({"error": f"Error al procesar la predicción: {str(error)}"}), 500


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=False)
