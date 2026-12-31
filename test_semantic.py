
from src.semantic_engine import (
    build_semantic_index,
    semantic_search
)

print("\nLoading research paper passages...")

# Sample passages for the first test
chunks = [
    {
        "text": "The Transformer architecture uses attention mechanisms instead of recurrent and convolutional networks.",
        "page": 3,
        "filename": "Attention Is All You Need"
    },
    {
        "text": "Multi-head attention allows the model to focus on different representation subspaces.",
        "page": 4,
        "filename": "Attention Is All You Need"
    },
    {
        "text": "The encoder and decoder are composed of multiple layers with feed-forward networks.",
        "page": 5,
        "filename": "Attention Is All You Need"
    },
    {
        "text": "Machine translation experiments demonstrate that the Transformer achieves strong translation performance.",
        "page": 6,
        "filename": "Attention Is All You Need"
    },
    {
        "text": "Scaled dot-product attention calculates similarity between queries and keys.",
        "page": 3,
        "filename": "Attention Is All You Need"
    }
]

try:
    index, metadata = build_semantic_index(chunks)

    print("\nSemantic index created successfully!")
    print("Total passages:", index.ntotal)

    query = "How does the Transformer use attention?"

    print("\nSearching:", query)

    results = semantic_search(
        query,
        index,
        metadata,
        top_k=3
    )

    print("\nTOP 3 SEARCH RESULTS")

    for number, result in enumerate(results, start=1):
        print(f"\nResult {number}")
        print("Page:", result["page"])
        print("Similarity:", round(result["similarity"], 4))
        print("Passage:", result["text"])

    print("\nSEMANTIC SEARCH TEST SUCCESSFUL!")

except Exception as error:
    print("\nSEMANTIC SEARCH ERROR:", error)
    raise
