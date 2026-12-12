import hashlib

from backend.app.ingestion.repository_loader import RepositoryLoader
from backend.app.ingestion.file_loader import FileLoader
from backend.app.ingestion.code_splitter import CodeSplitter
from backend.app.embeddings.embedding_model import EmbeddingModel
from backend.app.vectorstore.chroma_store import ChromaStore


def main():

    repo_url = (
         "https://github.com/ketantaluja5/FlightsAndSearchService"
    )

    # Step 1: Clone repository
    repository_loader = RepositoryLoader()
    repo = repository_loader.clone_repository(repo_url)

    # Step 2: Load source code files
    file_loader = FileLoader()
    documents = file_loader.load_files(repo)

    # Step 3: Generate code chunks
    chunk_size = 700
    chunk_overlap = 100

    code_splitter = CodeSplitter(
        chunk_size=chunk_size,
        chunk_overlap=chunk_overlap
    )

    chunks = code_splitter.split_documents(documents)

    # Step 4: Initialize embedding model
    embedding_model = EmbeddingModel()
    embeddings = embedding_model.get_embeddings()

    # Step 5: Generate collection name
    collection_key = (
        f"{repo_url}|"
        f"{repo.head.commit.hexsha}|"
        f"{embedding_model.model_name}|"
        f"{chunk_size}|{chunk_overlap}"
    )

    collection_id = hashlib.sha256(
        collection_key.encode("utf-8")
    ).hexdigest()[:24]

    collection_name = f"repo-{collection_id}"

    # Step 6: Initialize ChromaDB
    chroma_store = ChromaStore(
        embeddings=embeddings,
        collection_name=collection_name
    )

    # Step 7: Store documents
    stored_ids = chroma_store.add_documents(chunks)

    print("\n========== INDEXING SUMMARY ==========")

    print(f"Documents: {len(documents)}")
    print(f"Chunks: {len(chunks)}")
    print(f"Indexed records: {len(stored_ids)}")
    print(f"Collection: {collection_name}")

    # Step 8: Interactive semantic search
    while True:

        query = input("\nAsk about the repository: ").strip()

        if query.lower() == "exit":
            break

        if not query:
            continue

        results = chroma_store.similarity_search_with_score(
            query=query,
            k=5
        )

        print("\n========== RETRIEVAL RESULTS ==========")

        for index, (document, score) in enumerate(
            results,
            start=1
        ):

            metadata = document.metadata

            print(f"\nResult {index}")
            print(f"Distance: {score:.4f}")
            print(f"File: {metadata['file_path']}")
            print(f"Language: {metadata['language']}")

            print(
                f"Lines: {metadata['start_line']}"
                f" - {metadata['end_line']}"
            )

            print("\nSource Code:")
            print(document.page_content)

            print("-" * 60)


if __name__ == "__main__":
    main()