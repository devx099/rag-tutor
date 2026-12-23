from src.diagram_retriever import retrieve_diagram


questions = [
    "How does a vibrating rubber band produce sound?",
    "What are compression and rarefaction?",
    "How does sound reflect from a surface?",
    "How do humans produce sound using their vocal cords?",
    "How does a school bell produce sound?",
    "How do musical instruments produce sound?",
]


for question in questions:
    result = retrieve_diagram(question)

    print(f"\nQuestion: {question}")

    if result:
        print(f"Diagram: {result['filename']}")
        print(f"Score: {result['score']:.4f}")
    else:
        print("No relevant diagram found.")
