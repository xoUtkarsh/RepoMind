import asyncio
import json
import time

from pathlib import Path
from statistics import mean

from backend.app.embeddings.embedding_model import EmbeddingModel
from backend.app.vectorstore.chroma_store import ChromaStore

from backend.app.rag.hybrid_retriever import HybridRetriever
from backend.app.rag.reranker import Reranker

from backend.app.core.config import settings, PROJECT_ROOT

from evaluation.metrics import calculate_metrics


BASE_DIR = Path(__file__).resolve().parent

DATASET_PATH = BASE_DIR / "dataset" / "questions.json"

RESULTS_PATH = BASE_DIR / "results" / "retrieval_results.json"

TOP_K = 5

CANDIDATE_K = 20


async def main():

    collection_id = input(
        "Enter the indexed RepoMind collection ID: "
    ).strip()

    embedding_model = EmbeddingModel(
        model_name=settings.embedding_model
    )

    chroma_store = ChromaStore(
        embeddings=embedding_model.get_embeddings(),
        collection_name=collection_id,
        persist_directory=str(
            PROJECT_ROOT / settings.chroma_db_dir
        ),
        create_if_missing=False
    )

    hybrid_retriever = HybridRetriever(chroma_store)

    reranker = Reranker()

    with DATASET_PATH.open(
        "r",
        encoding="utf-8"
    ) as file:

        dataset = json.load(file)

    indexed_files = {
        document.metadata["file_path"]
        for document in hybrid_retriever.documents
    }

    # Ensure the evaluation dataset matches this repository.
    for item in dataset:

        missing_files = (
            set(item["expected_files"]) - indexed_files
        )

        if missing_files:
            raise ValueError(
                f"Expected files missing: {missing_files}"
            )

    def dense_retrieval(query):

        return chroma_store.similarity_search(
            query=query,
            k=TOP_K
        )

    def hybrid_retrieval(query):

        return hybrid_retriever.retrieve(
            query=query,
            k=CANDIDATE_K
        )[:TOP_K]

    def advanced_retrieval(query):

        candidates = hybrid_retriever.retrieve(
            query=query,
            k=CANDIDATE_K
        )

        return reranker.rerank(
            query=query,
            documents=candidates,
            top_k=TOP_K
        )

    strategies = {
        "dense": dense_retrieval,
        "hybrid": hybrid_retrieval,
        "hybrid_reranking": advanced_retrieval
    }

    # Warm up all strategies before measuring latency.
    for retrieve in strategies.values():
        retrieve(dataset[0]["question"])

    results = {}

    for strategy_name, retrieve in strategies.items():

        print(f"\nEvaluating: {strategy_name}")

        strategy_results = []

        for item in dataset:

            question = item["question"]

            start_time = time.perf_counter()

            documents = retrieve(question)

            latency = (
                time.perf_counter() - start_time
            )

            retrieved_files = [
                doc.metadata["file_path"]
                for doc in documents
            ]

            metrics = await calculate_metrics(
                retrieved_files=retrieved_files,
                expected_files=item["expected_files"]
            )

            strategy_results.append({
                "question": question,
                "expected_files": item["expected_files"],
                "retrieved_files": retrieved_files,
                "latency_seconds": latency,
                **metrics
            })

            print(
                f"Recall: {metrics['recall']:.2f} | "
                f"Precision: {metrics['precision']:.2f}"
            )

        summary = {
            "precision": mean(
                r["precision"] for r in strategy_results
            ),
            "recall": mean(
                r["recall"] for r in strategy_results
            ),
            "mrr": mean(
                r["reciprocal_rank"] for r in strategy_results
            ),
            "hit_rate": mean(
                r["hit_rate"] for r in strategy_results
            ),
            "average_latency": mean(
                r["latency_seconds"] for r in strategy_results
            )
        }

        results[strategy_name] = {
            "summary": summary,
            "details": strategy_results
        }

    report = {
        "collection_id": collection_id,
        "embedding_model": settings.embedding_model,
        "top_k": TOP_K,
        "candidate_k": CANDIDATE_K,
        "number_of_questions": len(dataset),
        "strategies": results
    }

    RESULTS_PATH.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    with RESULTS_PATH.open(
        "w",
        encoding="utf-8"
    ) as file:

        json.dump(
            report,
            file,
            indent=4
        )

    print("\n========== BENCHMARK SUMMARY ==========")

    for strategy, data in results.items():

        summary = data["summary"]

        print(f"\nStrategy: {strategy}")

        for metric, value in summary.items():
            print(f"{metric}: {value:.4f}")

    print(f"\nResults saved to: {RESULTS_PATH}")


if __name__ == "__main__":
    asyncio.run(main())