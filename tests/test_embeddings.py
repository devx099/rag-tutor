import requests

response = requests.post(
    "http://localhost:11434/api/embed",
    json={
        "model": "mxbai-embed-large",
        "input": "Photosynthesis converts sunlight into chemical energy."
    },
    timeout=120,
)

response.raise_for_status()

embedding = response.json()["embeddings"][0]

print("Embedding dimensions:", len(embedding))
print("First five values:", embedding[:5])