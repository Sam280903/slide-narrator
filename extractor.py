from pathlib import Path
from dataclasses import dataclass


@dataclass
class Slide:
    number: int
    title: str
    content: str
    notes: str


def extract_slides(path: str) -> list[Slide]:
    ext = Path(path).suffix.lower()
    if ext == ".pptx":
        return _extract_pptx(path)
    elif ext == ".pdf":
        return _extract_pdf(path)
    else:
        raise ValueError(f"Formato não suportado: {ext}. Use .pptx ou .pdf")


def _extract_pptx(path: str) -> list[Slide]:
    from pptx import Presentation

    prs = Presentation(path)
    slides = []

    for i, slide in enumerate(prs.slides, start=1):
        title = ""
        content_parts = []
        notes = ""

        for shape in slide.shapes:
            if not shape.has_text_frame:
                continue
            text = shape.text_frame.text.strip()
            if not text:
                continue
            if hasattr(shape, "placeholder_format") and shape.placeholder_format and shape.placeholder_format.idx == 0:
                title = text
            else:
                content_parts.append(text)

        if slide.has_notes_slide:
            notes = slide.notes_slide.notes_text_frame.text.strip()

        slides.append(Slide(
            number=i,
            title=title,
            content="\n".join(content_parts),
            notes=notes,
        ))

    return slides


def _extract_pdf(path: str) -> list[Slide]:
    import fitz  # pymupdf

    doc = fitz.open(path)
    slides = []

    for i, page in enumerate(doc, start=1):
        blocks = page.get_text("blocks")
        # Ordena por posição vertical
        blocks.sort(key=lambda b: b[1])

        lines = []
        for block in blocks:
            text = block[4].strip()
            if text:
                lines.append(text)

        # Primeira linha como título, restante como conteúdo
        title = lines[0] if lines else ""
        content = "\n".join(lines[1:]) if len(lines) > 1 else ""

        slides.append(Slide(
            number=i,
            title=title,
            content=content,
            notes="",
        ))

    doc.close()
    return slides
