"""
Uso:
  python main.py apresentacao.pptx
  python main.py apresentacao.pptx --provider openai --voice nova
  python main.py apresentacao.pptx --provider elevenlabs
  python main.py apresentacao.pptx --slides 1,3,5   # slides específicos
  python main.py apresentacao.pptx --no-merge        # mantém áudios separados
"""
import argparse
import os
from pathlib import Path

from dotenv import load_dotenv
from rich.console import Console
from rich.progress import track

from extractor import extract_slides
from narrator import generate_narration
from merger import merge_audio_files

load_dotenv()
console = Console()


def main():
    parser = argparse.ArgumentParser(description="Gera narração em áudio a partir de slides .pptx")
    parser.add_argument("pptx", help="Caminho do arquivo .pptx")
    parser.add_argument("--provider", choices=["openai", "elevenlabs"], default="openai")
    parser.add_argument("--voice", default="nova", help="Voz (openai: nova, onyx, alloy, echo, fable, shimmer)")
    parser.add_argument("--slides", help="Slides específicos, ex: 1,3,5")
    parser.add_argument("--no-merge", action="store_true", help="Não juntar os áudios em um único arquivo")
    parser.add_argument("--output", default="output", help="Pasta de saída")
    args = parser.parse_args()

    pptx_path = Path(args.pptx)
    if not pptx_path.exists():
        console.print(f"[red]Arquivo não encontrado: {pptx_path}[/red]")
        return
    if pptx_path.suffix.lower() not in (".pptx", ".pdf"):
        console.print("[red]Formato nao suportado. Use .pptx ou .pdf[/red]")
        return

    output_dir = Path(args.output) / pptx_path.stem
    output_dir.mkdir(parents=True, exist_ok=True)

    console.print(f"\n[bold blue]Slide Narrator[/bold blue] — {pptx_path.name}")
    console.print(f"Provider: [cyan]{args.provider}[/cyan]  Voz: [cyan]{args.voice}[/cyan]\n")

    # Extrai slides
    console.print("[yellow]Extraindo slides...[/yellow]")
    slides = extract_slides(str(pptx_path))

    if args.slides:
        indices = {int(n) for n in args.slides.split(",")}
        slides = [s for s in slides if s.number in indices]

    console.print(f"  {len(slides)} slide(s) encontrado(s)\n")

    # Seleciona TTS
    if args.provider == "openai":
        if not os.getenv("OPENAI_API_KEY"):
            console.print("[red]OPENAI_API_KEY não definida no .env[/red]")
            return
        from tts.openai_tts import synthesize
        def tts(text, path): return synthesize(text, path, voice=args.voice)
    else:
        if not os.getenv("ELEVENLABS_API_KEY"):
            console.print("[red]ELEVENLABS_API_KEY não definida no .env[/red]")
            return
        from tts.elevenlabs_tts import synthesize
        def tts(text, path): return synthesize(text, path)

    # Processa cada slide
    audio_paths = []
    for slide in track(slides, description="Gerando narração e áudio..."):
        narration = generate_narration(slide)
        audio_path = str(output_dir / f"slide_{slide.number:02d}.mp3")
        tts(narration, audio_path)
        audio_paths.append(audio_path)

        # Salva narração em texto para referência
        txt_path = output_dir / f"slide_{slide.number:02d}.txt"
        txt_path.write_text(narration, encoding="utf-8")

    # Junta áudios
    if not args.no_merge and len(audio_paths) > 1:
        final_path = str(output_dir / f"{pptx_path.stem}_narrado.mp3")
        merge_audio_files(audio_paths, final_path)
        console.print(f"\n[bold green]OK! Audio final:[/bold green] [cyan]{final_path}[/cyan]")
    elif len(audio_paths) == 1:
        console.print(f"\n[bold green]OK! Audio:[/bold green] [cyan]{audio_paths[0]}[/cyan]")
    else:
        console.print(f"\n[bold green]OK! Audios individuais em:[/bold green] [cyan]{output_dir}[/cyan]")

    console.print(f"[dim]Narrações em texto também salvas em {output_dir}[/dim]\n")


if __name__ == "__main__":
    main()
