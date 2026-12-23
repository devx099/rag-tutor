
from src.answer_generator import generate_answer


question = "How is sound produced by a vibrating object?"

result = generate_answer(question)

print(f"Question: {question}")
print("\nAnswer:")
print(result["answer"])

print("\nSource pages:")
print(result["sources"])

print("\nRelevant diagram:")

if result["diagram"]:
    print(result["diagram"]["filename"])
    print(f"Score: {result['diagram']['score']:.4f}")
else:
    print("No relevant diagram found.")