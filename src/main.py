# ==========================================
# ARCHIVO PRINCIPAL - PIPELINE ETL
# ==========================================

import os
import logging
from extract import extraer_datos
from transform import transformar_datos
from load import cargar_datos

# Configurar sistema de logs
os.makedirs("logs", exist_ok=True)
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s",
    handlers=[
        logging.FileHandler("logs/etl_pipeline.log", encoding="utf-8"),
        logging.StreamHandler()
    ]
)


def ejecutar_pipeline():
    """Ejecuta de forma secuencial las etapas Extract, Transform y Load."""
    logging.info("=== INICIO DEL PIPELINE ETL DE VIVIENDAS ===")
    try:
        datos_crudos = extraer_datos()
        datos_limpios, registro_calidad = transformar_datos(datos_crudos)
        cargar_datos(datos_limpios, registro_calidad)
        logging.info("=== PIPELINE ETL FINALIZADO CON ÉXITO ===")
    except Exception as error:
        logging.critical(f"El pipeline falló: {error}")
        raise


if __name__ == "__main__":
    ejecutar_pipeline()
