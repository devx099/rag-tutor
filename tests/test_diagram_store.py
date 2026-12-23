from src.diagram_store import build_diagram_store, load_diagram_store


build_diagram_store()

diagrams, embeddings = load_diagram_store()

print(f"Diagrams: {len(diagrams)}")
print(f"Embedding shape: {embeddings.shape}")

assert len(diagrams) == embeddings.shape[0]

print("Diagram store created successfully.")
