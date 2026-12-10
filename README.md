# Sistema Inteligente de Análisis y Predicción de Precios de Viviendas

Proyecto Final de **Programación IV - Ciencia de los Datos** desarrollado por **Eva Camila Fernandez Beras**.

Solución integral de Ciencia de Datos que abarca extracción, limpieza y validación automatizada (ETL), almacenamiento relacional en SQLite, análisis exploratorio y visualización, entrenamiento de modelos predictivos de Machine Learning, exposición mediante API REST en Flask y contenerización con Docker.

---

## Estructura del Repositorio

```text
proyecto_viviendas/
├── data/
│   ├── viviendas_proyecto_ciencia_datos.csv   # Dataset original (281 registros)
│   ├── viviendas_limpias.csv                  # Dataset limpio (280 registros)
│   └── registro_calidad.csv                   # Auditoría de limpieza e imputaciones
├── database/
│   └── viviendas.db                           # Base de datos SQLite (tabla viviendas_procesadas)
├── src/
│   ├── __init__.py
│   ├── extract.py                             # Extracción del CSV
│   ├── transform.py                           # Limpieza, validación y feature engineering
│   ├── load.py                                # Exportación CSV y carga en SQLite
│   ├── main.py                                # Orquestador principal del pipeline ETL
│   ├── train_model.py                         # Entrenamiento y evaluación de modelos ML
│   └── app.py                                 # API REST en Flask (/health, /summary, /predict)
├── airflow/
│   └── viviendas_dag.py                       # DAG básico de Airflow para programación diaria
├── notebooks/
│   └── analisis_viviendas.ipynb               # Notebook de exploración y visualizaciones
├── models/
│   ├── modelo_viviendas.pkl                   # Modelo Random Forest entrenado con joblib
│   └── metricas_modelos.csv                   # Comparativa MAE, RMSE y R2
├── visualizations/                            # Gráficos exportados (PNG y HTML interactivo)
├── logs/                                      # Registros de ejecución del ETL, ML y API
├── requirements.txt
├── Dockerfile
├── docker-compose.yml
└── README.md
