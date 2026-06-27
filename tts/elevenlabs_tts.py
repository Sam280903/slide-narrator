import os
from pathlib import Path


def synthesize(text: str, output_path: str, voice_id: str = "pNInz6obpgDQGcFmaJgB") -> str:
    """
    voice_id padrão: 'Adam' — voz masculina natural em inglês/PT.
    Para PT-BR nativo, troque pelo ID de uma voz da biblioteca do ElevenLabs.
    """
    try:
        from elevenlabs.client import ElevenLabs
        from elevenlabs import save
    except ImportError:
        raise ImportError("Instale: pip install elevenlabs")

    api_key = os.getenv("ELEVENLABS_API_KEY")
    if not api_key:
        raise ValueError("ELEVENLABS_API_KEY não definida no .env")

    el_client = ElevenLabs(api_key=api_key)
    audio = el_client.generate(
        text=text,
        voice=voice_id,
        model="eleven_multilingual_v2",
    )

    path = Path(output_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    save(audio, str(path))
    return str(path)
