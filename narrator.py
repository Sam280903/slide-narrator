import os
from openai import OpenAI
from dotenv import load_dotenv
from extractor import Slide

load_dotenv()
client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

SYSTEM_PROMPT = """Você é um narrador didático e natural em português brasileiro.
Receberá o conteúdo de um slide e deverá gerar uma narração em voz alta — como se estivesse explicando o conteúdo para uma audiência.

Regras:
- Escreva em português brasileiro claro e fluido
- Não mencione "o slide mostra" ou "no slide vemos" — fale diretamente sobre o conteúdo
- Seja explicativo, mas conciso (60 a 120 palavras por slide)
- Use linguagem natural, como numa apresentação real
- Não use marcadores, listas ou formatação — apenas texto corrido para narração
"""

def generate_narration(slide: Slide) -> str:
    parts = []
    if slide.title:
        parts.append(f"Título: {slide.title}")
    if slide.content:
        parts.append(f"Conteúdo: {slide.content}")
    if slide.notes:
        parts.append(f"Notas do apresentador: {slide.notes}")

    user_message = "\n".join(parts) if parts else "Slide sem conteúdo textual."

    response = client.chat.completions.create(
        model="gpt-4o",
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": user_message},
        ],
        max_tokens=512,
    )

    return response.choices[0].message.content.strip()
