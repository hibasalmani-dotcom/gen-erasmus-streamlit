FROM python:3.11-slim

WORKDIR /app

ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1
# Dossier des pièces justificatives (lu par app/telechargements.py, monté par docker-compose)
ENV UPLOAD_DIR=/app/secure_uploads

COPY requirements.txt ./
RUN pip install --no-cache-dir -r requirements.txt

# Code inclus dans l'image : elle démarre aussi sans le montage ./app de docker-compose.
# Les pièces des étudiants ne sont jamais copiées dans l'image (voir .dockerignore) ;
# les pièces de démonstration manquantes sont régénérées depuis la base au téléchargement.
COPY app ./app

RUN mkdir -p /app/secure_uploads

EXPOSE 8501

CMD ["streamlit", "run", "app/app.py", "--server.port=8501", "--server.address=0.0.0.0"]
