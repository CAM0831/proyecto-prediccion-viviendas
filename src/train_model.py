# ==========================================
# MÓDULO DE ENTRENAMIENTO DE MODELOS (ML)
# ==========================================

import os
import logging
import joblib
import numpy as np
import pandas as pd

from sklearn.model_selection import train_test_split
from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import OneHotEncoder
from sklearn.pipeline import Pipeline
from sklearn.linear_model import LinearRegression
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score

# Configurar logs
os.makedirs("logs", exist_ok=True)
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s",
    handlers=[
        logging.FileHandler("logs/entrenamiento_modelo.log", encoding="utf-8"),
        logging.StreamHandler()
    ]
)


def evaluar_modelo(nombre_modelo, modelo, X_prueba, y_prueba):
    """Calcula MAE, RMSE y R2 sobre el conjunto de prueba."""
    predicciones = modelo.predict(X_prueba)

    mae = mean_absolute_error(y_prueba, predicciones)
    rmse = np.sqrt(mean_squared_error(y_prueba, predicciones))
    r2 = r2_score(y_prueba, predicciones)

    return {
        "Modelo": nombre_modelo,
        "MAE_DOP": round(mae, 2),
        "RMSE_DOP": round(rmse, 2),
        "R2": round(r2, 4)
    }


def entrenar_modelos(
    ruta_datos="data/viviendas_limpias.csv",
    ruta_modelo="models/modelo_viviendas.pkl",
    ruta_metricas="models/metricas_modelos.csv"
):
    """Entrena Regresión Lineal y Random Forest, compara métricas y guarda el mejor modelo."""
    logging.info("=== INICIO DEL ENTRENAMIENTO DE MODELOS ===")

    try:
        # 1. Cargar dataset limpio
        viviendas_df = pd.read_csv(ruta_datos)

        # Excluir el registro con precio imputado para entrenar solo con precios reales
        if "precio_dop_imputado" in viviendas_df.columns:
            viviendas_df = viviendas_df[viviendas_df["precio_dop_imputado"] == False].copy()

        logging.info(f"Registros reales utilizados para modelado: {len(viviendas_df)}")

        # 2. Definir variables predictoras (X) y variable objetivo (y)
        columnas_numericas = [
            "habitaciones",
            "banos",
            "metros_cuadrados",
            "antiguedad_anios",
            "parqueos"
        ]
        columnas_categoricas = [
            "zona",
            "tipo_propiedad",
            "estado_propiedad"
        ]

        X = viviendas_df[columnas_numericas + columnas_categoricas]
        y = viviendas_df["precio_dop"]

        # 3. Dividir en entrenamiento (80%) y prueba (20%)
        X_entrenamiento, X_prueba, y_entrenamiento, y_prueba = train_test_split(
            X, y, test_size=0.20, random_state=42
        )

        # 4. Preprocesamiento de variables categóricas
        preprocesador = ColumnTransformer(
            transformers=[
                ("categoricas", OneHotEncoder(handle_unknown="ignore"), columnas_categoricas)
            ],
            remainder="passthrough"
        )

        # 5. Definir ambos modelos dentro de un Pipeline
        pipeline_lineal = Pipeline(steps=[
            ("preprocesamiento", preprocesador),
            ("modelo", LinearRegression())
        ])

        pipeline_rf = Pipeline(steps=[
            ("preprocesamiento", preprocesador),
            ("modelo", RandomForestRegressor(n_estimators=200, random_state=42))
        ])

        # 6. Entrenar modelos
        logging.info("Entrenando Regresión Lineal...")
        pipeline_lineal.fit(X_entrenamiento, y_entrenamiento)

        logging.info("Entrenando Random Forest Regressor...")
        pipeline_rf.fit(X_entrenamiento, y_entrenamiento)

        # 7. Evaluar ambos modelos
        resultados = [
            evaluar_modelo("Regresión Lineal", pipeline_lineal, X_prueba, y_prueba),
            evaluar_modelo("Random Forest Regressor", pipeline_rf, X_prueba, y_prueba)
        ]
        resultados_df = pd.DataFrame(resultados)

        print("\n==========================================")
        print("COMPARACIÓN DE MÉTRICAS EN CONJUNTO DE PRUEBA")
        print("==========================================")
        print(resultados_df.to_string(index=False))

        # 8. Seleccionar el mejor modelo según mayor R2
        mejor_fila = resultados_df.sort_values(by="R2", ascending=False).iloc[0]
        nombre_mejor = mejor_fila["Modelo"]

        if nombre_mejor == "Random Forest Regressor":
            modelo_final = pipeline_rf
        else:
            modelo_final = pipeline_lineal

        # 9. Guardar métricas y modelo final con joblib
        os.makedirs(os.path.dirname(ruta_modelo), exist_ok=True)
        resultados_df.to_csv(ruta_metricas, index=False)
        joblib.dump(modelo_final, ruta_modelo)

        logging.info(f"Modelo seleccionado y guardado en {ruta_modelo}: {nombre_mejor} (R2 = {mejor_fila['R2']})")
        logging.info("=== ENTRENAMIENTO FINALIZADO CON ÉXITO ===")

        return resultados_df

    except Exception as error:
        logging.error(f"Error durante el entrenamiento: {error}")
        raise


if __name__ == "__main__":
    entrenar_modelos()
