import hashlib
import logging
import re
import time

from threading import RLock

import chromadb

from backend.app.core.config import settings, PROJECT_ROOT

from backend.app.rag.hybrid_retriever import HybridRetriever
from backend.app.rag.reranker import Reranker

from backend.app.ingestion.repository_loader import RepositoryLoader
from backend.app.ingestion.file_loader import FileLoader
from backend.app.ingestion.code_splitter import CodeSplitter

from backend.app.embeddings.embedding_model import EmbeddingModel
from backend.app.vectorstore.chroma_store import ChromaStore

from backend.app.llm.model import LocalLLM
from backend.app.rag.chain import RAGChain


logger = logging.getLogger(__name__)


class RepositoryService:
    def __init__(self):

        self.lock = RLock()

        self.repository_dir = (PROJECT_ROOT / settings.repository_dir).resolve()

        self.chroma_db_dir = (PROJECT_ROOT / settings.chroma_db_dir).resolve()

        self.chroma_db_dir.mkdir(parents=True, exist_ok=True)

        self.embedding_model = EmbeddingModel(model_name=settings.embedding_model)

        self.llm = LocalLLM(
            model_name=settings.llm_model, max_new_tokens=settings.max_new_tokens
        )

        self.reranker = Reranker()

        self.hybrid_retrievers = {}

        self.client = chromadb.PersistentClient(path=str(self.chroma_db_dir))

        logger.info("Repository service initialized")

    def normalize_url(self, repo_url: str) -> str:

        repo_url = repo_url.strip().rstrip("/")

        pattern = (
            r"https://github\.com/"
            r"[A-Za-z0-9-]+/[A-Za-z0-9_.-]+"
        )

        if not re.fullmatch(pattern, repo_url):
            raise ValueError("Invalid GitHub repository URL")

        repo_name = repo_url.split("/")[-1].removesuffix(".git")

        if repo_name in {"", ".", ".."}:
            raise ValueError("Invalid repository name")

        return repo_url.removesuffix(".git") + ".git"

    def generate_collection_id(self, repo_url: str, commit_sha: str) -> str:

        collection_key = (
            f"{repo_url}|"
            f"{commit_sha}|"
            f"{settings.embedding_model}|"
            f"{settings.chunk_size}|"
            f"{settings.chunk_overlap}"
        )

        collection_hash = hashlib.sha256(collection_key.encode("utf-8")).hexdigest()[
            :24
        ]

        return f"repo-{collection_hash}"

    def index_repository(self, repo_url: str) -> dict:

        repo_url = self.normalize_url(repo_url)

        with self.lock:
            logger.info("Indexing repository: %s", repo_url)

            # Step 1: Clone repository
            repository_loader = RepositoryLoader(base_dir=str(self.repository_dir))

            repo = repository_loader.clone_repository(repo_url)

            commit_sha = repo.head.commit.hexsha

            collection_id = self.generate_collection_id(repo_url, commit_sha)

            # Step 2: Check for an existing completed index
            for repository in self.list_repositories():
                if repository["collection_id"] == collection_id:
                    return repository

            # Step 3: Load source files
            documents = FileLoader().load_files(repo)

            if not documents:
                raise ValueError("Repository contains no supported source files")

            # Step 4: Split documents into chunks
            code_splitter = CodeSplitter(
                chunk_size=settings.chunk_size, chunk_overlap=settings.chunk_overlap
            )

            chunks = code_splitter.split_documents(documents)

            if not chunks:
                raise ValueError("No code chunks generated")

            # Step 5: Initialize vector store
            chroma_store = ChromaStore(
                embeddings=self.embedding_model.get_embeddings(),
                collection_name=collection_id,
                persist_directory=str(self.chroma_db_dir),
            )

            # Step 6: Generate and store embeddings
            chroma_store.add_documents(chunks)

            repository_info = {
                "collection_id": collection_id,
                "repo_url": repo_url,
                "repo_name": (repo_url.split("/")[-1].removesuffix(".git")),
                "commit_sha": commit_sha,
                "total_files": len(documents),
                "total_chunks": len(chunks),
                "status": "indexed",
            }

            # Step 7: Persist repository information
            collection = self.client.get_collection(
                name=collection_id, embedding_function=None
            )

            collection.modify(metadata=repository_info)

            logger.info("Repository indexed successfully: %s", collection_id)

            return repository_info

    def list_repositories(self) -> list[dict]:

        with self.lock:
            repositories = []

            for collection in self.client.list_collections():
                collection_name = (
                    collection if isinstance(collection, str) else collection.name
                )

                collection = self.client.get_collection(
                    name=collection_name, embedding_function=None
                )

                metadata = collection.metadata or {}

                if metadata.get("status") == "indexed":
                    repositories.append(metadata)

            return repositories

    def get_repository(self, collection_id: str) -> dict:

        for repository in self.list_repositories():
            if repository["collection_id"] == collection_id:
                return repository

        raise LookupError("Indexed repository not found")

    def chat(
        self,
        collection_id: str,
        question: str,
        top_k: int = 5,
        history: list[dict] | None = None,
        language: str | None = None,
        file_path: str | None = None,
    ) -> dict:

        question = question.strip()

        if not question:
            raise ValueError("Question cannot be empty")

        with self.lock:
            self.get_repository(collection_id)

            start_time = time.perf_counter()

            chroma_store = ChromaStore(
                embeddings=self.embedding_model.get_embeddings(),
                collection_name=collection_id,
                persist_directory=str(self.chroma_db_dir),
                create_if_missing=False,
            )

            if collection_id not in self.hybrid_retrievers:
                self.hybrid_retrievers[collection_id] = HybridRetriever(chroma_store)

            rag_chain = RAGChain(
                chroma_store=chroma_store,
                llm=self.llm,
                top_k=top_k,
                hybrid_retriever=self.hybrid_retrievers[collection_id],
                reranker=self.reranker,
            )

            response = rag_chain.invoke(
                question=question,
                history=history,
                language=language,
                file_path=file_path,
            )

            response["response_time"] = round(time.perf_counter() - start_time, 3)

            return response

    def delete_repository(self, collection_id: str) -> dict:

        with self.lock:
            self.get_repository(collection_id)

            self.client.delete_collection(name=collection_id)
            
            self.hybrid_retrievers.pop(collection_id, None)

            logger.info("Repository index deleted: %s", collection_id)

            return {
                "message": "Repository index deleted successfully",
                "collection_id": collection_id,
            }
