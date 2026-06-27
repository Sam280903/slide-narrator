"""
Gera um audio de amostra com todas as vozes do OpenAI para comparar.
"""
import os
import sys
sys.stdout.reconfigure(encoding='utf-8')

from dotenv import load_dotenv
load_dotenv()

from tts.openai_tts import synthesize, VOICES

SAMPLE_TEXT = (
    "Bem-vindo a nossa apresentacao. Hoje vamos explorar os principais conceitos "
    "sobre inteligencia artificial e como ela esta transformando o mercado de trabalho "
    "e a sociedade em geral. Prepare-se para uma jornada fascinante pelo futuro da tecnologia."
)

def compare():
    print("=" * 50)
    print("Comparador de Vozes OpenAI TTS")
    print("=" * 50)

    if not os.getenv("OPENAI_API_KEY"):
        print("OPENAI_API_KEY nao encontrada no .env")
        return

    os.makedirs("output/compare", exist_ok=True)

    for voice, descricao in VOICES.items():
        print(f"\nGerando voz: {voice} ({descricao})...")
        try:
            path = synthesize(SAMPLE_TEXT, f"output/compare/{voice}.mp3", voice=voice)
            print(f"  Salvo em: {path}")
        except Exception as e:
            print(f"  Erro: {e}")

    print("\n" + "=" * 50)
    print("Amostras geradas em output/compare/")
    print("Vozes disponiveis:")
    for voice, descricao in VOICES.items():
        print(f"  {voice}: {descricao}")
    print("\nPara usar uma voz: python main.py arquivo.pdf --voice nome_da_voz")

if __name__ == "__main__":
    compare()
