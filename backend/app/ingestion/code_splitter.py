from langchain_core.documents import Document
from langchain_text_splitters import (
    RecursiveCharacterTextSplitter,
    Language
)


class CodeSplitter:

    LANGUAGE_MAPPING = {
        "python": Language.PYTHON,
        "java": Language.JAVA,
        "javascript": Language.JS,
        "typescript": Language.TS,
        "html": Language.HTML,
        "markdown": Language.MARKDOWN
    }

    def __init__(
        self,
        chunk_size: int = 1000,
        chunk_overlap: int = 150
    ):
        self.chunk_size = chunk_size
        self.chunk_overlap = chunk_overlap

    def get_splitter(self, language: str):

        settings = {
            "chunk_size": self.chunk_size,
            "chunk_overlap": self.chunk_overlap,
            "add_start_index": True,
            "strip_whitespace": False
        }

        if language in self.LANGUAGE_MAPPING:

            return RecursiveCharacterTextSplitter.from_language(
                language=self.LANGUAGE_MAPPING[language],
                **settings
            )

        return RecursiveCharacterTextSplitter(
            **settings
        )

    def split_documents(
        self,
        documents: list[Document]
    ) -> list[Document]:

        all_chunks = []

        for document in documents:

            language = document.metadata.get(
                "language",
                "text"
            )

            splitter = self.get_splitter(language)

            chunks = splitter.split_documents([document])

            source = document.page_content

            for index, chunk in enumerate(chunks):

                start_index = chunk.metadata["start_index"]

                if start_index < 0:
                    raise ValueError(
                        "Unable to locate chunk in source file: "
                        f"{document.metadata.get('file_path')}"
                    )

                end_index = (
                    start_index + len(chunk.page_content)
                )

                start_line = (
                    source.count("\n", 0, start_index) + 1
                )

                end_line = (
                    source.count("\n", 0, end_index - 1) + 1
                )

                chunk.metadata.update({
                    "chunk_index": index,
                    "start_line": start_line,
                    "end_line": end_line,
                    "chunk_size": len(chunk.page_content)
                })

                all_chunks.append(chunk)

        print(f"Total files processed: {len(documents)}")
        print(f"Total chunks generated: {len(all_chunks)}")

        return all_chunks