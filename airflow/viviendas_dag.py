# ==========================================
# DAG BÁSICO DE AIRFLOW - PIPELINE ETL
# ==========================================

from datetime import datetime, timedelta
from airflow import DAG
from airflow.operators.python import PythonOperator
import sys
import os

# Agregar carpeta src al path para importar los módulos
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "src")))

from extract import extraer_datos
from transform import transformar_datos
from load import cargar_datos


def tarea_etl_completa():
    """Ejecuta el flujo ETL completo dentro de Airflow."""
    datos_crudos = extraer_datos()
    datos_limpios, registro_calidad = transformar_datos(datos_crudos)
    cargar_datos(datos_limpios, registro_calidad)


argumentos_defecto = {
    "owner": "graciela_leonardo",
    "depends_on_past": False,
    "retries": 1,
    "retry_delay": timedelta(minutes=5),
}

with DAG(
    dag_id="etl_viviendas_santodomingo",
    default_args=argumentos_defecto,
    description="Pipeline ETL automatizado para análisis y predicción de precios de viviendas",
    schedule_interval="@daily",
    start_date=datetime(2026, 1, 1),
    catchup=False,
    tags=["ciencia_datos", "etl", "viviendas"],
) as dag:

    ejecutar_etl = PythonOperator(
        task_id="ejecutar_pipeline_etl",
        python_callable=tarea_etl_completa,
    )

    ejecutar_etl
