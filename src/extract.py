# ==========================================
# MÓDULO DE EXTRACCIÓN (EXTRACT)
# ==========================================

import os
import logging
import pandas as pd


def extraer_datos(ruta_archivo="data/viviendas_proyecto_ciencia_datos.csv"):
    """Lee el archivo CSV original y devuelve un DataFrame."""
    logging.info(f"Iniciando extracción desde: {ruta_archivo}")

    if not os.path.exists(ruta_archivo):
        logging.error(f"No se encontró el archivo en la ruta: {ruta_archivo}")
        raise FileNotFoundError(f"Archivo no encontrado: {ruta_archivo}")

    try:
        viviendas_df = pd.read_csv(ruta_archivo)
        logging.info(f"Extracción exitosa. Registros leídos: {len(viviendas_df)}")
        return viviendas_df
    except Exception as error:
        logging.error(f"Error al leer el archivo CSV: {error}")
        raise
