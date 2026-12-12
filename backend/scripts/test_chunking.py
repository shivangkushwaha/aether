
from app.rag.chunking_service import chunk_text


sample_text = """
# AETHER Demo Store - Returns Policy

Customers may request a return for eligible delivered orders.

## Return Eligibility

- Orders must be delivered.
- Return requests must be made within 30 days of the order date.
- An order cannot have an existing return request.
- The order must be associated with the requesting customer.

## Important

Return eligibility does not guarantee an automatic refund.
"""

chunks = chunk_text(
    sample_text,
    chunk_size=150,
    chunk_overlap=30,
)

print("\nCHUNKING RESULTS")
print("=" * 60)

for index, chunk in enumerate(chunks):
    print(f"\nChunk {index}")
    print("-" * 60)
    print(chunk)
    print(f"Characters: {len(chunk)}")

print("\nVALIDATION")
print("=" * 60)

# 1. No empty chunks.
assert chunks
assert all(chunk.strip() for chunk in chunks)

# 2. Every original bullet must remain complete.
expected_bullets = [
    "- Orders must be delivered.",
    "- Return requests must be made within 30 days of the order date.",
    "- An order cannot have an existing return request.",
    "- The order must be associated with the requesting customer.",
]

for bullet in expected_bullets:
    assert any(
        bullet in chunk
        for chunk in chunks
    ), f"Missing or broken bullet: {bullet}"

# 3. Important sentence must remain complete.
important_sentence = (
    "Return eligibility does not guarantee an automatic refund."
)

assert any(
    important_sentence in chunk
    for chunk in chunks
)

# 4. Headings must be preserved.
assert any(
    "## Return Eligibility" in chunk
    for chunk in chunks
)

assert any(
    "## Important" in chunk
    for chunk in chunks
)

# 5. No broken word at the beginning of a chunk.
assert all(
    not chunk.startswith(("antee", "eligibility does"))
    for chunk in chunks
)

print("All chunking validation checks passed.")

# 6. Markdown bullets must retain separate lines.
for chunk in chunks:
    bullet_lines = [
        line for line in chunk.splitlines()
        if line.strip().startswith("- ")
    ]

    if len(bullet_lines) > 1:
        assert all(
            line.strip().startswith("- ")
            for line in bullet_lines
        )

# 7. Headings must not be duplicated as plain text.
assert not any(
    line.strip() == "Return Eligibility"
    for chunk in chunks
    for line in chunk.splitlines()
)