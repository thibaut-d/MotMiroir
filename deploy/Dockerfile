FROM python:3.13-slim
WORKDIR /app
COPY serveur/requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY serveur serveur
RUN install -d -o 65534 -g 65534 /donnees
USER 65534:65534
CMD ["python", "-B", "-m", "serveur.service"]
