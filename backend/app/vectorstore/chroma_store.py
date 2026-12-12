import hashlib
from pathlib import Path

from langchain_chroma import Chroma
from langchain_core.documents import Document
from langchain_core.embeddings import Embeddings


class ChromaStore:

    def __init__(
    self,
    embeddings: Embeddings,
    collection_name: str,
    persist_directory: str = "data/chroma_db",
    create_if_missing: bool = True
    ):
        self.persist_directory = Path(
        persist_directory
    ).resolve()

        self.persist_directory.mkdir(
        parents=True,
        exist_ok=True
    )

        self.vector_store = Chroma(
        collection_name=collection_name,
        embedding_function=embeddings,
        persist_directory=str(self.persist_directory),
        create_collection_if_not_exists=create_if_missing
    )

        print(f"ChromaDB initialized: {collection_name}")

    def add_documents(
        self,
        documents: list[Document]
    ) -> list[str]:

        if not documents:
            raise ValueError("No documents available for indexing")

        ids = []

        for document in documents:

            metadata = document.metadata

            unique_key = (
                f"{metadata['repository']}|"
                f"{metadata['commit_sha']}|"
                f"{metadata['file_path']}|"
                f"{metadata['chunk_index']}"
            )

            document_id = hashlib.sha256(
                unique_key.encode("utf-8")
            ).hexdigest()

            ids.append(document_id)

        print(f"Indexing {len(documents)} documents...")

        stored_ids = []

        batch_size = 128

        for start in range(0, len(documents), batch_size):

            end = start + batch_size

            stored_ids.extend(
                self.vector_store.add_documents(
                    documents=documents[start:end],
                    ids=ids[start:end]
                )
            )

        print("Documents indexed successfully")

        return stored_ids

    def similarity_search(
        self,
        query: str,
        k: int = 5
    ) -> list[Document]:

        return self.vector_store.similarity_search(
            query=query,
            k=k
        )

    def similarity_search_with_score(
        self,
        query: str,
        k: int = 5
    ):

        return self.vector_store.similarity_search_with_score(
            query=query,
            k=k
        )

    def get_retriever(self, k: int = 5):

        return self.vector_store.as_retriever(
            search_type="similarity",
            search_kwargs={"k": k}
        )