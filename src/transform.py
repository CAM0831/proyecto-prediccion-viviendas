
# MÓDULO DE TRANSFORMACIÓN (TRANSFORM)


import logging
import numpy as np
import pandas as pd


def transformar_datos(viviendas_df):
    """Limpia duplicados, imputa valores nulos, valida rangos y crea variables nuevas."""
    logging.info("Iniciando etapa de transformación y limpieza de datos.")

    try:
        viviendas_limpio_df = viviendas_df.copy()
        registros_originales = len(viviendas_limpio_df)

        # 1. Eliminar registros duplicados
        duplicados = int(viviendas_limpio_df.duplicated().sum())
        viviendas_limpio_df = viviendas_limpio_df.drop_duplicates()

        # 2. Validar que precio_dop y metros_cuadrados sean positivos
        precios_invalidos = int(
            (viviendas_limpio_df["precio_dop"].notnull() & (viviendas_limpio_df["precio_dop"] <= 0)).sum()
        )
        metros_invalidos = int(
            (viviendas_limpio_df["metros_cuadrados"].notnull() & (viviendas_limpio_df["metros_cuadrados"] <= 0)).sum()
        )

        # Convertir valores no positivos en nulos para tratarlos en la imputación
        viviendas_limpio_df.loc[viviendas_limpio_df["precio_dop"] <= 0, "precio_dop"] = np.nan
        viviendas_limpio_df.loc[viviendas_limpio_df["metros_cuadrados"] <= 0, "metros_cuadrados"] = np.nan

        # 3. Marcar filas que serán imputadas (trazabilidad)
        viviendas_limpio_df["habitaciones_imputadas"] = viviendas_limpio_df["habitaciones"].isnull()
        viviendas_limpio_df["metros_imputados"] = viviendas_limpio_df["metros_cuadrados"].isnull()
        viviendas_limpio_df["precio_dop_imputado"] = viviendas_limpio_df["precio_dop"].isnull()

        habitaciones_faltantes = int(viviendas_limpio_df["habitaciones_imputadas"].sum())
        metros_faltantes = int(viviendas_limpio_df["metros_imputados"].sum())
        precios_faltantes = int(viviendas_limpio_df["precio_dop_imputado"].sum())

        # 4. Imputar valores faltantes usando la mediana por tipo de propiedad
        columnas_imputar = ["habitaciones", "metros_cuadrados", "precio_dop"]
        for columna in columnas_imputar:
            medianas_por_tipo = viviendas_limpio_df.groupby("tipo_propiedad")[columna].transform("median")
            viviendas_limpio_df[columna] = viviendas_limpio_df[columna].fillna(medianas_por_tipo)

        # 5. Crear variable nueva: precio por metro cuadrado
        viviendas_limpio_df["precio_por_m2"] = (
            viviendas_limpio_df["precio_dop"] / viviendas_limpio_df["metros_cuadrados"]
        ).round(2)

        # 6. Guardar resumen de calidad de datos
        registro_calidad_df = pd.DataFrame({
            "Indicador": [
                "Registros originales",
                "Duplicados eliminados",
                "Habitaciones imputadas",
                "Metros cuadrados imputados",
                "Precios imputados",
                "Precios inválidos",
                "Superficies inválidas",
                "Registros finales"
            ],
            "Cantidad": [
                registros_originales,
                duplicados,
                habitaciones_faltantes,
                metros_faltantes,
                precios_faltantes,
                precios_invalidos,
                metros_invalidos,
                len(viviendas_limpio_df)
            ]
        })

        logging.info(
            f"Transformación completada: {len(viviendas_limpio_df)} registros finales, "
            f"{duplicados} duplicado eliminado, "
            f"{habitaciones_faltantes + metros_faltantes + precios_faltantes} valores imputados."
        )

        return viviendas_limpio_df, registro_calidad_df

    except Exception as error:
        logging.error(f"Error durante la transformación de datos: {error}")
        raise
