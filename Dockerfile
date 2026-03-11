FROM python:3.11-slim

WORKDIR /app

# instalar ffmpeg
RUN apt-get update && apt-get install -y ffmpeg

# copiar dependências
COPY requirements.txt .

# instalar dependências python
RUN pip install --no-cache-dir -r requirements.txt

# copiar código
COPY . .

# criar pasta de vídeos temporária
RUN mkdir -p /tmp/videos

EXPOSE 5000

# 1 worker, timeout 10 minutos
CMD ["gunicorn", "-w", "1", "-b", "0.0.0.0:5000", "--timeout", "600", "app:app"]