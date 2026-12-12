
import re

from app.core.config import settings


def chunk_text(
    text: str,
    chunk_size: int | None = None,
    chunk_overlap: int | None = None,
) -> list[str]:

    chunk_size = (
        settings.CHUNK_SIZE
        if chunk_size is None
        else chunk_size
    )
    chunk_overlap = (
        settings.CHUNK_OVERLAP
        if chunk_overlap is None
        else chunk_overlap
    )

    if chunk_size <= 0:
        raise ValueError("chunk_size must be greater than zero")

    if chunk_overlap < 0 or chunk_overlap >= chunk_size:
        raise ValueError(
            "chunk_overlap must be non-negative "
            "and smaller than chunk_size"
        )

    text = text.replace("\r\n", "\n").replace("\r", "\n")
    text = re.sub(r"[ \t]+", " ", text)
    text = re.sub(r"\n{3,}", "\n\n", text).strip()

    if not text:
        return []

    lines = text.splitlines()

    chunks = []
    current = ""
    active_heading = ""

    def flush_chunk():
        nonlocal current

        if current.strip():
            chunks.append(current.strip())

        current = ""

    def add_content(content: str):
        nonlocal current

        content = content.strip()
        if not content:
            return

        prefix = (
            f"{active_heading}\n"
            if active_heading and not content.startswith("#")
            else ""
        )

        candidate_content = f"{prefix}{content}".strip()

        candidate = (
            f"{current}\n{content}".strip()
            if current
            else candidate_content
        )

        if len(candidate) <= chunk_size:
            current = candidate
            return

        flush_chunk()

        # Every new chunk receives its section heading.
        current = candidate_content

    def process_paragraph(paragraph: list[str]):
        if not paragraph:
            return

        content = " ".join(paragraph).strip()

        if len(content) <= chunk_size:
            add_content(content)
            return

        sentences = re.split(r"(?<=[.!?])\s+", content)

        for sentence in sentences:
            sentence = sentence.strip()

            if not sentence:
                continue

            if len(sentence) > chunk_size:
                words = sentence.split()
                part = ""

                for word in words:
                    candidate = f"{part} {word}".strip()

                    if len(candidate) > chunk_size and part:
                        add_content(part)
                        part = word
                    else:
                        part = candidate

                if part:
                    add_content(part)

            else:
                add_content(sentence)

    paragraph = []

    for line in lines:
        stripped = line.strip()

        if not stripped:
            process_paragraph(paragraph)
            paragraph = []
            continue

        if stripped.startswith("#"):
            process_paragraph(paragraph)
            paragraph = []

            flush_chunk()
            active_heading = stripped
            add_content(active_heading)
            continue

        if stripped.startswith(("- ", "* ", "+ ")):
            process_paragraph(paragraph)
            paragraph = []

            add_content(stripped)
            continue

        paragraph.append(stripped)

    process_paragraph(paragraph)
    flush_chunk()

    return chunks
