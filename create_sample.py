"""Cria um .pptx de exemplo para testar o projeto."""
from pptx import Presentation
from pptx.util import Inches, Pt

prs = Presentation()
blank_layout = prs.slide_layouts[1]  # título + conteúdo

slides_data = [
    {
        "title": "Inteligência Artificial no Mundo Moderno",
        "content": "• Transformação digital em todas as indústrias\n• Automação de tarefas repetitivas\n• Criação de novas oportunidades de trabalho",
        "notes": "Introduzir o tema de forma ampla, mostrando o impacto da IA em diferentes setores.",
    },
    {
        "title": "O que é Machine Learning?",
        "content": "• Subárea da Inteligência Artificial\n• Algoritmos que aprendem com dados\n• Sem programação explícita de regras",
        "notes": "Explicar de forma simples, usando exemplos do dia a dia como recomendações do Netflix.",
    },
    {
        "title": "Aplicações Práticas",
        "content": "• Reconhecimento facial e de voz\n• Diagnóstico médico assistido\n• Veículos autônomos\n• Assistentes virtuais",
        "notes": "Mostrar exemplos concretos que o público já usa no cotidiano.",
    },
    {
        "title": "Desafios e Considerações Éticas",
        "content": "• Privacidade e uso de dados\n• Viés algorítmico\n• Impacto no mercado de trabalho\n• Regulamentação e governança",
        "notes": "Abordar o lado crítico da tecnologia, incentivando reflexão sobre uso responsável.",
    },
    {
        "title": "O Futuro da IA",
        "content": "• IA Generativa e modelos de linguagem\n• Computação quântica + IA\n• Colaboração humano-máquina\n• Democratização do acesso",
        "notes": "Encerrar com perspectivas otimistas, ressaltando que humanos e IA podem trabalhar juntos.",
    },
]

for data in slides_data:
    slide = prs.slides.add_slide(blank_layout)
    slide.shapes.title.text = data["title"]
    slide.placeholders[1].text = data["content"]
    notes_slide = slide.notes_slide
    notes_slide.notes_text_frame.text = data["notes"]

prs.save("exemplo.pptx")
print("Arquivo 'exemplo.pptx' criado com sucesso!")
