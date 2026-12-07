# Imagen para Hugging Face Spaces (SDK Docker). Hugging Face exige el usuario 1000 y el puerto 7860.
FROM python:3.13-slim

RUN useradd -m -u 1000 user
USER user
ENV HOME=/home/user PATH=/home/user/.local/bin:$PATH PYTHONUNBUFFERED=1
WORKDIR /home/user/app

COPY --chown=user requirements.txt .
RUN pip install --no-cache-dir --user -r requirements.txt

COPY --chown=user . .
# Descarga el modelo de embeddings (~2.2 GB) al construir la imagen, así la app despierta más rápido.
RUN cd src && python -c "from semantic import _modelo, E5; _modelo(E5[\"modelo\"])"

EXPOSE 7860
CMD ["streamlit", "run", "app/app.py", "--server.port", "7860", "--server.address", "0.0.0.0"]
