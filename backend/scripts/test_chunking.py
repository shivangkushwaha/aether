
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

assert all(chunk.strip() for chunk in chunks)

# The complete sentence must be preserved.
assert any(
    "Return eligibility does not guarantee an automatic refund."
    in chunk
    for chunk in chunks
)

# No chunk should begin with a broken word fragment.
assert all(
    not chunk.startswith("antee")
    for chunk in chunks
)

print("Chunking validation passed.")
