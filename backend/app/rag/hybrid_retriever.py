import re
from collections import defaultdict

from langsmith import traceable

from rank_bm25 import BM25Okapi
from langchain_core.documents import Document

from backend.app.vectorstore.chroma_store import ChromaStore


class HybridRetriever:

    def __init__(self, chroma_store: ChromaStore):

        self.chroma_store = chroma_store

        self.documents = self.load_documents()

        self.tokenized_documents = [
            self.tokenize(
                doc.metadata["file_path"]
                + "\n"
                + doc.page_content
            )
            for doc in self.documents
        ]

        self.bm25 = (
            BM25Okapi(self.tokenized_documents)
            if self.tokenized_documents
            else None
        )

    @staticmethod
    def tokenize(text: str) -> list[str]:

        # Split camelCase identifiers.
        text = re.sub(
            r"([a-z0-9])([A-Z])",
            r"\1 \2",
            text
        )

        # Extract words, numbers and other identifier parts.
        return re.findall(
            r"[A-Za-z0-9]+",
            text.lower()
        )

    def load_documents(self) -> list[Document]:

        data = self.chroma_store.vector_store.get(
            include=["documents", "metadatas"]
        )

        return [
            Document(
                page_content=content,
                metadata=metadata,
                id=document_id
            )
            for document_id, content, metadata in zip(
                data["ids"],
                data["documents"],
                data["metadatas"]
            )
        ]

    @staticmethod
    def document_key(document: Document) -> tuple:

        metadata = document.metadata

        return (
            metadata["repository"],
            metadata["commit_sha"],
            metadata["file_path"],
            metadata["chunk_index"]
        )

    @staticmethod
    def matches_filter(
        document: Document,
        filters: dict
    ) -> bool:

        return all(
            document.metadata.get(key) == value
            for key, value in filters.items()
        )

    
    @traceable(name="BM25 Retrieval", run_type="retriever")
    def sparse_search(
        self,
        query: str,
        k: int,
        filters: dict
    ) -> list[Document]:

        if self.bm25 is None:
            return []

        query_tokens = self.tokenize(query)

        if not query_tokens:
            return []

        scores = self.bm25.get_scores(query_tokens)

        query_token_set = set(query_tokens)

        ranked_indices = sorted(
            range(len(self.documents)),
            key=lambda index: scores[index],
            reverse=True
        )

        results = []

        for index in ranked_indices:

            document = self.documents[index]

            if not self.matches_filter(document, filters):
                continue

            if not query_token_set.intersection(
                self.tokenized_documents[index]
            ):
                continue

            results.append(document)

            if len(results) >= k:
                break

        return results
    
    
    @traceable(name="Dense Retrieval", run_type="retriever")
    def dense_search(
        self,
        query: str,
        k: int,
        filters: dict
    ) -> list[Document]:

        search_kwargs = {}

        if len(filters) == 1:
            search_kwargs["filter"] = filters

        elif len(filters) > 1:
            search_kwargs["filter"] = {
                "$and": [
                    {key: value}
                    for key, value in filters.items()
                ]
            }

        return self.chroma_store.vector_store.similarity_search(
            query=query,
            k=k,
            **search_kwargs
        )

    
    @traceable(name="Reciprocal Rank Fusion")
    def reciprocal_rank_fusion(
        self,
        ranked_lists: list[list[Document]],
        rank_constant: int = 60
    ) -> list[Document]:

        scores = defaultdict(float)
        documents = {}

        for ranked_documents in ranked_lists:

            for rank, document in enumerate(
                ranked_documents,
                start=1
            ):

                key = self.document_key(document)

                scores[key] += 1 / (rank_constant + rank)

                documents[key] = document

        sorted_keys = sorted(
            scores,
            key=scores.get,
            reverse=True
        )

        return [
            documents[key]
            for key in sorted_keys
        ]

    
    @traceable(name="Hybrid Retrieval", run_type="retriever")
    def retrieve(
        self,
        query: str,
        k: int = 20,
        filters: dict | None = None
    ) -> list[Document]:

        filters = filters or {}

        dense_results = self.dense_search(
            query=query,
            k=k,
            filters=filters
        )

        sparse_results = self.sparse_search(
            query=query,
            k=k,
            filters=filters
        )

        combined_results = self.reciprocal_rank_fusion([
            dense_results,
            sparse_results
        ])

        return combined_results[:k]