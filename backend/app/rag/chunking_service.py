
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
        raise ValueError(
            "chunk_size must be greater than zero"
        )

    if chunk_overlap < 0 or chunk_overlap >= chunk_size:
        raise ValueError(
            "chunk_overlap must be non-negative "
            "and smaller than chunk_size"
        )

    # Preserve paragraph and Markdown boundaries.
    text = text.replace("\r\n", "\n").replace("\r", "\n")
    text = re.sub(r"[ \t]+", " ", text)
    text = re.sub(r"\n{3,}", "\n\n", text)
    text = text.strip()

    if not text:
        return []

    chunks = []
    start = 0
    text_length = len(text)

    while start < text_length:

        end = min(start + chunk_size, text_length)

        if end < text_length:

            # Prefer natural boundaries near the end
            # of the current chunk.
            search_start = start + chunk_size // 2

            boundaries = [
                "\n\n",
                "\n",
                ". ",
                "? ",
                "! ",
                "; ",
                " ",
            ]

            positions = [
                text.rfind(
                    boundary,
                    search_start,
                    end,
                )
                for boundary in boundaries
            ]

            valid_positions = [
                position
                for position in positions
                if position > start
            ]

            if valid_positions:
                boundary_position = max(valid_positions)

                # Include punctuation, exclude whitespace.
                if text[boundary_position] == ".":
                    end = boundary_position + 1
                elif text[boundary_position] in "?!":
                    end = boundary_position + 1
                else:
                    end = boundary_position

            else:
                # If no boundary exists, extend to the next
                # whitespace instead of splitting a word.
                next_space = text.find(" ", end)

                if next_space != -1:
                    end = next_space
                else:
                    end = text_length

        chunk = text[start:end].strip()

        if chunk:
            chunks.append(chunk)

        if end >= text_length:
            break

        # Calculate the next starting position with overlap.
        next_start = max(start + 1, end - chunk_overlap)

        # Never start a chunk in the middle of a word.
        while (
            next_start < text_length
            and not text[next_start - 1].isspace()
        ):
            next_start += 1

        start = next_start

    return chunks
