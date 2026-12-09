import os
import uuid
import shutil
import imageio_ffmpeg
from flask import Flask, request, jsonify, send_from_directory
import yt_dlp

app = Flask(__name__)
PASTA_DOWNLOADS = "downloads"
os.makedirs(PASTA_DOWNLOADS, exist_ok=True)


def eh_link_valido(url):
    dominios = ("instagram.com", "instagr.am", "x.com", "twitter.com")
    return any(d in url.lower() for d in dominios)


@app.route("/")
def inicio():
    return send_from_directory(".", "index.html")


@app.route("/api/buscar", methods=["POST"])
def buscar_video():
    dados = request.get_json()
    url = dados.get("url", "").strip()

    if not url:
        return jsonify({"erro": "Link vazio."}), 400

    if not eh_link_valido(url):
        return jsonify({"erro": "Por enquanto, o ClipFlow suporta apenas links do Instagram e do X (Twitter)."}), 400

    try:
        with yt_dlp.YoutubeDL({"quiet": True, "no_warnings": True}) as ydl:
            info = ydl.extract_info(url, download=False)

        formatos = info.get("formats", [])
        alturas = [
            min(f.get("width") or 0, f.get("height") or 0)
            for f in formatos
            if f.get("width") and f.get("height")
        ]
        qualidade_max = max(alturas, default=0)

        opcoes_res = []
        if qualidade_max >= 1080:
            opcoes_res.append({
                "id": "1080",
                "titulo": "MP4 1080p (Full HD)",
                "subtitulo": "Máxima nitidez"
            })
        if qualidade_max >= 720:
            opcoes_res.append({
                "id": "720",
                "titulo": "MP4 720p (HD)",
                "subtitulo": "Arquivo menor • Ótima qualidade"
            })
        if not opcoes_res:
            label = f"MP4 {qualidade_max}p" if qualidade_max else "MP4 Melhor disponível"
            opcoes_res.append({
                "id": "best",
                "titulo": label,
                "subtitulo": "Qualidade original do vídeo"
            })

        return jsonify({
            "plataforma": info.get("extractor_key", "Rede Social"),
            "titulo": info.get("title", "video"),
            "opcoes": opcoes_res
        })
    except Exception as erro:
        return jsonify({"erro": f"Erro ao consultar vídeo: {str(erro)}"}), 500


@app.route("/api/baixar")
def baixar_video():
    url = request.args.get("url", "").strip()
    res = request.args.get("res", "best")

    if not url or not eh_link_valido(url):
        return "Link inválido. Use um link do Instagram ou X (Twitter).", 400

    id_unico = str(uuid.uuid4())[:8]
    caminho_saida = os.path.join(PASTA_DOWNLOADS, f"video_{id_unico}.%(ext)s")
    ffmpeg_caminho = shutil.which("ffmpeg") or imageio_ffmpeg.get_ffmpeg_exe()

    opcoes = {
        "format": "bestvideo[ext=mp4]+bestaudio[ext=m4a]/best[ext=mp4]/best",
        "ffmpeg_location": ffmpeg_caminho,
        "outtmpl": caminho_saida,
        "merge_output_format": "mp4",
        "quiet": True,
        "no_warnings": True,
    }

    if res in ("720", "1080"):
        opcoes["format_sort"] = [f"res:{res}", "vcodec:h264", "ext:mp4:m4a"]

    try:
        with yt_dlp.YoutubeDL(opcoes) as ydl:
            info = ydl.extract_info(url, download=True)
            caminho_real = ydl.prepare_filename(info)
            nome_arquivo = os.path.basename(caminho_real)

        return send_from_directory(PASTA_DOWNLOADS, nome_arquivo, as_attachment=True)
    except Exception as erro:
        return f"Erro ao baixar vídeo: {str(erro)}", 500


if __name__ == "__main__":
    porta = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=porta, debug=False)
