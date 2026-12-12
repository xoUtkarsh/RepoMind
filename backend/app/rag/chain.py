from langchain_core.output_parsers import StrOutputParser
from langchain_core.runnables import RunnableSequence

from backend.app.llm.model import LocalLLM
from backend.app.rag.prompts import RAG_PROMPT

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
        top_k: int = 5
    ):
        self.retriever = chroma_store.get_retriever(
            k=top_k
        )

        self.model = llm.get_model()

        self.parser = StrOutputParser()

        self.chain = RunnableSequence(
            RAG_PROMPT,
            self.model,
            self.parser
        )

    def invoke(self, question: str) -> dict:

        question = question.strip()

        if not question:
            raise ValueError("Question cannot be empty")

        # Step 1: Retrieval
        documents = self.retriever.invoke(question)

        if not documents:

            return {
                "question": question,
                "answer": "No relevant source code was retrieved.",
                "sources": []
            }

        # Step 2: Augmentation
        context = format_documents(documents)

        # Step 3: Generation
        answer = self.chain.invoke({
            "context": context,
            "question": question
        })

        # Step 4: Source references
        sources = get_source_references(documents)

        return {
            "question": question,
            "answer": answer,
            "sources": sources
        }