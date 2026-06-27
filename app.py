import os
import sys
import uuid
import threading
from pathlib import Path
from flask import Flask, render_template, request, jsonify, send_file
from dotenv import load_dotenv

load_dotenv()
sys.path.insert(0, os.path.dirname(__file__))

from extractor import extract_slides
from narrator import generate_narration
from merger import merge_audio_files
from tts.openai_tts import synthesize

app = Flask(__name__)
app.config['MAX_CONTENT_LENGTH'] = 100 * 1024 * 1024  # 100MB

UPLOAD_DIR = Path("uploads")
OUTPUT_DIR = Path("output/web")
UPLOAD_DIR.mkdir(exist_ok=True)
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

ALLOWED = {".pdf", ".pptx"}


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/generate", methods=["POST"])
def generate():
    file = request.files.get("file")
    voice = request.form.get("voice", "nova")

    if not file or not file.filename:
        return jsonify({"error": "Nenhum arquivo enviado"}), 400

    ext = Path(file.filename).suffix.lower()
    if ext not in ALLOWED:
        return jsonify({"error": "Formato invalido. Use .pdf ou .pptx"}), 400

    job_id = str(uuid.uuid4())[:8]
    upload_path = UPLOAD_DIR / f"{job_id}{ext}"
    file.save(str(upload_path))

    try:
        slides = extract_slides(str(upload_path))
        if not slides:
            return jsonify({"error": "Nenhum conteudo encontrado no arquivo"}), 400

        job_dir = OUTPUT_DIR / job_id
        job_dir.mkdir(parents=True, exist_ok=True)

        audio_paths = []
        for slide in slides:
            narration = generate_narration(slide)
            audio_path = str(job_dir / f"slide_{slide.number:02d}.mp3")
            synthesize(narration, audio_path, voice=voice)
            audio_paths.append(audio_path)

        output_name = f"{Path(file.filename).stem}_narrado.mp3"
        final_path = str(job_dir / output_name)

        if len(audio_paths) > 1:
            merge_audio_files(audio_paths, final_path)
        else:
            import shutil
            shutil.copy(audio_paths[0], final_path)

        upload_path.unlink(missing_ok=True)

        return jsonify({
            "filename": f"{job_id}/{output_name}",
            "slides": len(slides),
        })

    except Exception as e:
        upload_path.unlink(missing_ok=True)
        return jsonify({"error": str(e)}), 500


@app.route("/download/<path:filename>")
def download(filename):
    path = OUTPUT_DIR / filename
    if not path.exists():
        return jsonify({"error": "Arquivo nao encontrado"}), 404
    return send_file(str(path), as_attachment=True)


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(debug=False, host="0.0.0.0", port=port)
