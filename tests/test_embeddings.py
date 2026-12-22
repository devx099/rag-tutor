from src.ollama_client import embed, chat


def main():
    # Test embeddings
    texts = [
        "Sound is produced by vibrating objects.",
        "Light travels through a vacuum.",
    ]

    vectors = embed(texts)

    print("Embedding test")
    print("Number of vectors:", len(vectors))
    print("Vector dimensions:", len(vectors[0]))

    # Test chat generation
    print("\nChat test")

    answer = chat(
        system="You are a helpful science tutor.",
        user="Explain sound in two sentences.",
    )

    print("Qwen response:")
    print(answer)


if __name__ == "__main__":
    main()

