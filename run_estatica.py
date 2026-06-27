import sys
import os
sys.stdout.reconfigure(encoding='utf-8')
sys.path.insert(0, os.path.dirname(__file__))

from pathlib import Path
from dotenv import load_dotenv
from rich.progress import track
from rich.console import Console

load_dotenv()

from extractor import extract_slides
from narrator import generate_narration
from merger import merge_audio_files
from tts.openai_tts import synthesize

console = Console(force_terminal=True, legacy_windows=False)

matches = list(Path(r"C:\Users\user\Downloads").glob("14*"))
if not matches:
    print("Arquivo 14. Estatica fetal.pdf nao encontrado")
    sys.exit(1)

pdf_path = matches[0]
print(f"Arquivo encontrado: {pdf_path.name}")

output_dir = Path("output") / "14. Estatica fetal"
output_dir.mkdir(parents=True, exist_ok=True)

print("Extraindo slides...")
slides = extract_slides(str(pdf_path))
print(f"  {len(slides)} slide(s) encontrado(s)")

audio_paths = []
for slide in track(slides, description="Gerando narracao e audio..."):
    narration = generate_narration(slide)
    audio_path = str(output_dir / f"slide_{slide.number:02d}.mp3")
    synthesize(narration, audio_path, voice="nova")
    audio_paths.append(audio_path)
    (output_dir / f"slide_{slide.number:02d}.txt").write_text(narration, encoding="utf-8")

if len(audio_paths) > 1:
    final_path = str(output_dir / "Estatica_fetal_narrado.mp3")
    merge_audio_files(audio_paths, final_path)
    print(f"OK! Audio final: {final_path}")

print(f"Narracoes salvas em {output_dir}")
