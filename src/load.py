# ==========================================
# MÓDULO DE CARGA (LOAD)
# ==========================================

import os
import sqlite3
import logging
import pandas as pd


def cargar_datos(
    viviendas_limpio_df,
    registro_calidad_df,
    ruta_csv_limpio="data/viviendas_limpias.csv",
    ruta_registro="data/registro_calidad.csv",
    ruta_bd="database/viviendas.db"
):
    """Exporta los CSV procesados y carga la tabla en SQLite."""
    logging.info("Iniciando etapa de carga de datos.")

    try:
        os.makedirs(os.path.dirname(ruta_csv_limpio), exist_ok=True)
        os.makedirs(os.path.dirname(ruta_bd), exist_ok=True)

        # 1. Guardar archivos CSV
        viviendas_limpio_df.to_csv(ruta_csv_limpio, index=False)
        registro_calidad_df.to_csv(ruta_registro, index=False)
        logging.info(f"Dataset limpio exportado en: {ruta_csv_limpio}")

        # 2. Guardar en SQLite
        conexion = sqlite3.connect(ruta_bd)
        viviendas_limpio_df.to_sql(
            name="viviendas_procesadas",
            con=conexion,
            if_exists="replace",
            index=False
        )

        # 3. Consulta de verificación en SQLite
        consulta = "SELECT COUNT(*) AS total FROM viviendas_procesadas;"
        total_en_bd = pd.read_sql_query(consulta, conexion)["total"].iloc[0]
        conexion.close()

        logging.info(f"Carga en SQLite exitosa ({ruta_bd}). Registros verificados en tabla: {total_en_bd}")

    except Exception as error:
        logging.error(f"Error durante la carga de datos: {error}")
        raise
