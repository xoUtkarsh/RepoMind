from sentence_transformers import CrossEncoder
from langchain_core.documents import Document

from langsmith import traceable

class Reranker:

    def __init__(
        self,
        model_name: str = (
            "cross-encoder/ms-marco-MiniLM-L6-v2"
        )
    ):

        print(f"Loading reranker: {model_name}")

        self.model = CrossEncoder(
            model_name,
            device="cpu",
            max_length=512
        )

        print("Reranker loaded successfully")

    
    @traceable(name="Cross Encoder Reranking", run_type="chain")
    def rerank(
        self,
        query: str,
        documents: list[Document],
        top_k: int = 5
    ) -> list[Document]:

        if not documents:
            return []

        pairs = [
            (
                query,
                document.metadata["file_path"]
                + "\n"
                + document.page_content
            )
            for document in documents
        ]

        scores = self.model.predict(
            pairs,
            batch_size=8,
            show_progress_bar=False
        )

        ranked = sorted(
            zip(documents, scores),
            key=lambda item: float(item[1]),
            reverse=True
        )

        return [
            document
            for document, score in ranked[:top_k]
        ]