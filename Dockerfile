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

# criar pasta de vídeos
RUN mkdir -p videos

EXPOSE 5000

CMD ["gunicorn", "-w", "1", "-b", "0.0.0.0:5000", "--timeout", "300", "app:app"]