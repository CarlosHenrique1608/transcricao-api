from flask import Flask, request, jsonify
import uuid
import os
import threading
import subprocess

BASE_DIR = "/tmp/jobs"
os.makedirs(BASE_DIR, exist_ok=True)

app = Flask(__name__)

# Função que roda em background
def processar_job(job_id, m3u8_url):
    pasta = os.path.join(BASE_DIR, job_id)
    os.makedirs(pasta, exist_ok=True)

    audio_path = os.path.join(pasta, "audio.mp3")

    # Baixar áudio usando yt-dlp
    ydl_opts = {
        'http_headers': {
            'Referer': 'https://player.pandavideo.com.br/',
            'User-Agent': 'Mozilla/5.0'
        },
        'outtmpl': os.path.join(pasta, 'audio.%(ext)s'),
        'format': 'bestaudio/best',
        'postprocessors': [{
            'key': 'FFmpegExtractAudio',
            'preferredcodec': 'mp3',
            'preferredquality': '64',  # menor qualidade para economizar RAM
        }],
        'quiet': True,
    }

    import yt_dlp
    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
        ydl.download([m3u8_url])

    # Transcrição com Whisper Tiny para economizar RAM
    from faster_whisper import WhisperModel
    model = WhisperModel("tiny", device="cpu", compute_type="int8")
    segments, info = model.transcribe(audio_path, language="pt", vad_filter=True)

    texto = " ".join([seg.text for seg in segments])

    with open(os.path.join(pasta, "transcricao.txt"), "w", encoding="utf-8") as f:
        f.write(texto)

# Rota para criar o job
@app.route("/transcrever", methods=["POST"])
def criar_job():
    data = request.json
    m3u8_url = data.get("m3u8")
    if not m3u8_url:
        return jsonify({"error": "Informe o campo 'm3u8'"}), 400

    job_id = str(uuid.uuid4())
    threading.Thread(target=processar_job, args=(job_id, m3u8_url), daemon=True).start()

    return jsonify({"job_id": job_id, "status": "processing"})

# Rota para consultar resultado
@app.route("/resultado/<job_id>", methods=["GET"])
def consultar_job(job_id):
    pasta = os.path.join(BASE_DIR, job_id)
    arquivo = os.path.join(pasta, "transcricao.txt")
    if os.path.exists(arquivo):
        with open(arquivo, "r", encoding="utf-8") as f:
            texto = f.read()
        return jsonify({"job_id": job_id, "status": "done", "transcricao": texto})
    else:
        return jsonify({"job_id": job_id, "status": "processing"}), 202

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)