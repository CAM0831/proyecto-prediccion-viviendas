# ==========================================
# DOCKERFILE - API PRECIOS DE VIVIENDAS
# ==========================================

FROM python:3.11-slim

# Evitar archivos temporales de Python y mostrar logs en tiempo real
ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

# Directorio de trabajo dentro del contenedor
WORKDIR /app

# Instalar dependencias del proyecto
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copiar carpetas y código del proyecto
COPY data/ ./data/
COPY src/ ./src/
COPY models/ ./models/
COPY database/ ./database/
COPY logs/ ./logs/

# Exponer el puerto de la API Flask
EXPOSE 5000

# Comando para iniciar la API
CMD ["python", "src/app.py"]
