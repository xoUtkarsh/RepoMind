from collections import Counter

from backend.app.ingestion.repository_loader import RepositoryLoader
from backend.app.ingestion.file_loader import FileLoader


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

    # Step 3: Display results
    print("\n========== INGESTION SUMMARY ==========")
    print(f"Total documents: {len(documents)}")

    languages = Counter(
        doc.metadata["language"]
        for doc in documents
    )

    print("\nDocuments by language:")

    for language, count in languages.items():
        print(f"{language}: {count}")

    if documents:
        print("\n========== SAMPLE DOCUMENT ==========")

        document = documents[0]

        print("\nMetadata:")
        print(document.metadata)

        print("\nContent:")
        print(document.page_content[:1000])


if __name__ == "__main__":
    main()