from pathlib import Path
from openai import OpenAI

client = OpenAI()

VOICES = {
    "alloy": "Neutra e clara",
    "echo": "Masculina suave",
    "fable": "Expressiva",
    "onyx": "Masculina grave",
    "nova": "Feminina jovem",
    "shimmer": "Feminina calorosa",
}


def synthesize(text: str, output_path: str, voice: str = "nova") -> str:
    response = client.audio.speech.create(
        model="tts-1-hd",
        voice=voice,
        input=text,
        response_format="mp3",
    )
    path = Path(output_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    response.stream_to_file(str(path))
    return str(path)


def list_voices() -> dict:
    return VOICES
