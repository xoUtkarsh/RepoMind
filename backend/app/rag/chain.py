from langchain_core.output_parsers import StrOutputParser

from langsmith import traceable

from backend.app.llm.model import LocalLLM
from backend.app.rag.prompts import RAG_PROMPT
from backend.app.rag.hybrid_retriever import HybridRetriever
from backend.app.rag.reranker import Reranker
from backend.app.rag.query_rewriter import QueryRewriter

from backend.app.rag.retriever import (
    format_documents,
    get_source_references
)

from backend.app.vectorstore.chroma_store import ChromaStore


class RAGChain:

    def __init__(
        self,
        chroma_store: ChromaStore,
        llm: LocalLLM,
        top_k: int = 5,
        hybrid_retriever: HybridRetriever | None = None,
        reranker: Reranker | None = None
    ):

        self.top_k = top_k

        self.retriever = (
            hybrid_retriever
            or HybridRetriever(chroma_store)
        )

        self.reranker = reranker or Reranker()

        self.query_rewriter = QueryRewriter(llm)

        self.chain = (
            RAG_PROMPT
            | llm.get_model()
            | StrOutputParser()
        )
        
        
    @traceable(name="RepoMind RAG Pipeline", run_type="chain")
    def invoke(
        self,
        question: str,
        history: list[dict] | None = None,
        language: str | None = None,
        file_path: str | None = None
    ) -> dict:

        question = question.strip()

        if not question:
            raise ValueError("Question cannot be empty")

        # 1. Rewrite follow-up questions.
        search_query = self.query_rewriter.rewrite(
            question=question,
            history=history
        )

        # 2. Prepare metadata filters.
        filters = {}

        if language:
            filters["language"] = language

        if file_path:
            filters["file_path"] = file_path

        # 3. Retrieve initial candidates.
        candidates = self.retriever.retrieve(
            query=search_query,
            k=max(20, self.top_k),
            filters=filters
        )

        # 4. Rerank and select the best chunks.
        documents = self.reranker.rerank(
            query=search_query,
            documents=candidates,
            top_k=self.top_k
        )

        if not documents:

            return {
                "question": question,
                "search_query": search_query,
                "answer": "No matching source code was retrieved.",
                "sources": []
            }

        # 5. Build context.
        context = format_documents(documents)

        # 6. Generate grounded answer.
        answer = self.chain.invoke({
            "context": context,
            "question": search_query
        })

        # 7. Generate source references.
        sources = get_source_references(documents)

        return {
            "question": question,
            "search_query": search_query,
            "answer": answer,
            "sources": sources
        }