import subprocess
from pathlib import Path


def merge_audio_files(audio_paths: list[str], output_path: str, pause_ms: int = 800) -> str:
    Path(output_path).parent.mkdir(parents=True, exist_ok=True)

    # Cria arquivo de lista para o ffmpeg
    list_file = Path(output_path).parent / "_list.txt"
    silence_path = Path(output_path).parent / "_silence.mp3"

    # Gera silêncio de pausa
    subprocess.run([
        "ffmpeg", "-y", "-f", "lavfi",
        "-i", f"anullsrc=r=24000:cl=mono",
        "-t", str(pause_ms / 1000),
        "-q:a", "9", "-acodec", "libmp3lame",
        str(silence_path)
    ], check=True, capture_output=True)

    # Monta lista intercalando áudios e silêncios
    entries = []
    for i, path in enumerate(audio_paths):
        entries.append(f"file '{Path(path).resolve()}'")
        if i < len(audio_paths) - 1:
            entries.append(f"file '{silence_path.resolve()}'")

    list_file.write_text("\n".join(entries), encoding="utf-8")

    subprocess.run([
        "ffmpeg", "-y", "-f", "concat", "-safe", "0",
        "-i", str(list_file),
        "-c", "copy", output_path
    ], check=True, capture_output=True)

    list_file.unlink(missing_ok=True)
    silence_path.unlink(missing_ok=True)

    return output_path
