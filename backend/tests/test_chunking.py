from collections import Counter

from backend.app.ingestion.repository_loader import RepositoryLoader
from backend.app.ingestion.file_loader import FileLoader
from backend.app.ingestion.code_splitter import CodeSplitter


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

    # Step 3: Split source code
    code_splitter = CodeSplitter(
        chunk_size=1000,
        chunk_overlap=150
    )

    chunks = code_splitter.split_documents(documents)

    # Step 4: Display statistics
    print("\n========== CHUNKING SUMMARY ==========")

    print(f"Original documents: {len(documents)}")
    print(f"Generated chunks: {len(chunks)}")

    if not chunks:
        raise ValueError("No source code chunks generated")

    average_size = sum(
        len(chunk.page_content)
        for chunk in chunks
    ) / len(chunks)

    print(f"Average chunk size: {average_size:.2f}")

    languages = Counter(
        chunk.metadata["language"]
        for chunk in chunks
    )

    print("\nChunks by language:")

    for language, count in languages.items():
        print(f"{language}: {count}")

    # Step 5: Display sample chunks
    print("\n========== SAMPLE CHUNKS ==========")

    for chunk in chunks[:3]:

        print("\nMetadata:")
        print(chunk.metadata)

        print("\nContent:")
        print(chunk.page_content)

        print("-" * 60)


if __name__ == "__main__":
    main()