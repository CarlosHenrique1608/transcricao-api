from flask import Flask, request, jsonify
import yt_dlp
import os
import uuid
from faster_whisper import WhisperModel

app = Flask(__name__)

# carregar whisper uma vez
# Para Free Render
model = WhisperModel("base", device="cpu", compute_type="int8")

BASE_DIR = "/tmp/videos"
os.makedirs(BASE_DIR, exist_ok=True)

def baixar_audio(m3u8_url, pasta):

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
            'preferredquality': '192',
        }],
    }

    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
        ydl.download([m3u8_url])

    return os.path.join(pasta, "audio.mp3")


def transcrever(audio):

    segments, info = model.transcribe(audio, language="pt", vad_filter=True)

    texto = ""

    for seg in segments:
        texto += seg.text + " "

    return texto


@app.route("/transcrever", methods=["POST"])
def api_transcrever():

    data = request.json
    m3u8 = data["m3u8"]

    video_id = str(uuid.uuid4())
    pasta = os.path.join(BASE_DIR, video_id)

    os.makedirs(pasta)

    audio = baixar_audio(m3u8, pasta)

    texto = transcrever(audio)

    with open(os.path.join(pasta, "transcricao.txt"), "w") as f:
        f.write(texto)

    return jsonify({
        "video_id": video_id,
        "transcricao": texto
    })


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)