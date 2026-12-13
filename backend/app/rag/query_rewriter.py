from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser

from langsmith import traceable

from backend.app.llm.model import LocalLLM


REWRITE_PROMPT = ChatPromptTemplate.from_messages([
    (
        "system",
        """Rewrite the latest question as a standalone
        software repository search query.

        Use the conversation only to resolve missing references.
        Preserve class names, methods and technical identifiers.

        Do not answer the question.
        Return only the rewritten search query."""
    ),
    (
        "human",
        """Previous conversation:
        {history}

        Latest question:
        {question}"""
    )
])


class QueryRewriter:

    def __init__(self, llm: LocalLLM):

        self.chain = (
            REWRITE_PROMPT
            | llm.get_model()
            | StrOutputParser()
        )

    
    @traceable(name="Query Rewriting", run_type="chain")
    def rewrite(
        self,
        question: str,
        history: list[dict] | None = None
    ) -> str:

        if not history:
            return question

        formatted_history = "\n".join(
            f"{message['role']}: "
            f"{message['content'][:1000]}"
            for message in history[-6:]
        )

        rewritten_query = self.chain.invoke({
            "history": formatted_history,
            "question": question
        }).strip()

        if not rewritten_query:
            return question

        return rewritten_query.splitlines()[0][:2000]