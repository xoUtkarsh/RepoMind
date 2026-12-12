from backend.app.embeddings.embedding_model import EmbeddingModel
from backend.app.vectorstore.chroma_store import ChromaStore
from backend.app.llm.model import LocalLLM
from backend.app.rag.chain import RAGChain


def main():

    collection_name = input(
        "Enter existing ChromaDB collection name: "
    ).strip()

    if not collection_name:
        raise ValueError("Collection name is required")

    # Step 1: Load embedding model
    embedding_model = EmbeddingModel()

    # Step 2: Open existing vector database
    chroma_store = ChromaStore(
        embeddings=embedding_model.get_embeddings(),
        collection_name=collection_name,
        create_if_missing=False
    )

    # Step 3: Load local language model
    llm = LocalLLM(
        max_new_tokens=256
    )

    # Step 4: Initialize RAG pipeline
    rag_chain = RAGChain(
        chroma_store=chroma_store,
        llm=llm,
        top_k=5
    )

    print("\n========== REPOMIND AI ASSISTANT ==========")
    print("Ask anything about your indexed repository.")
    print("Type 'exit' to quit.")

    while True:

        question = input("\nYou: ").strip()

        if question.lower() == "exit":
            break

        if not question:
            continue

        response = rag_chain.invoke(question)

        print("\nRepoMind:")
        print(response["answer"])

        print("\nRetrieved Sources:")

        for source in response["sources"]:

            print(
                f"[{source['reference']}] "
                f"{source['file_path']}"
            )

            print(
                f"Lines: {source['start_line']}"
                f"-{source['end_line']}"
            )

            print(source["github_url"])
            print()

        print("-" * 60)


if __name__ == "__main__":
    main()
    