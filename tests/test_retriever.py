
from src.retriever import retrieve


queries = [
    "How is sound produced by a vibrating object?",
    "What is the difference between compression and rarefaction?",
    "How does the human ear detect sound?",
    "Explain photosynthesis in plants.",
    "What is the capital of France?",
]

for query in queries:
    results = retrieve(query)

    print(f"\n{'=' * 65}")
    print(f"Query: {query}")

    for index, result in enumerate(results, start=1):
        print(
            f"{index}. Score: {result['score']:.4f} | "
            f"Pages: {result['page_numbers']} | "
            f"Heading: {result['heading']}"
        )
        print(result["text"][:180])

query = "Explain photosynthesis in plants."
results = retrieve(query)

if not results:
    print("\nCorrectly rejected an unrelated question.")
else:
    print("\nUnexpectedly retrieved results.")