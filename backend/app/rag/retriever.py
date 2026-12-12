from urllib.parse import quote

from langchain_core.documents import Document


def format_documents(documents: list[Document]) -> str:

    formatted_docs = []

    for index, document in enumerate(documents, start=1):

        metadata = document.metadata

        formatted_document = (
            f"Source [{index}]\n"
            f"File: {metadata['file_path']}\n"
            f"Language: {metadata['language']}\n"
            f"Lines: {metadata['start_line']}"
            f"-{metadata['end_line']}\n\n"
            f"{document.page_content}"
        )

        formatted_docs.append(formatted_document)

    return "\n\n".join(formatted_docs)


def get_source_references(
    documents: list[Document]
) -> list[dict]:

    sources = []

    for index, document in enumerate(documents, start=1):

        metadata = document.metadata

        repository = (
            metadata["repository"]
            .rstrip("/")
            .removesuffix(".git")
        )

        commit_sha = metadata["commit_sha"]

        file_path = metadata["file_path"]

        start_line = metadata["start_line"]
        end_line = metadata["end_line"]

        github_url = (
            f"{repository}/blob/{commit_sha}/"
            f"{quote(file_path, safe='/')}"
            f"#L{start_line}-L{end_line}"
        )

        sources.append({
            "reference": index,
            "file_path": file_path,
            "language": metadata["language"],
            "start_line": start_line,
            "end_line": end_line,
            "github_url": github_url
        })

    return sources