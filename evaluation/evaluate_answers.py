import csv
import json
import time

from pathlib import Path

from backend.app.core.config import settings, PROJECT_ROOT

from backend.app.embeddings.embedding_model import EmbeddingModel
from backend.app.vectorstore.chroma_store import ChromaStore
from backend.app.llm.model import LocalLLM
from backend.app.rag.chain import RAGChain


BASE_DIR = Path(__file__).resolve().parent

DATASET_PATH = BASE_DIR / "dataset" / "questions.json"

RESULTS_PATH = BASE_DIR / "results" / "answer_evaluation.csv"


def main():

    collection_id = input(
        "Enter indexed RepoMind collection ID: "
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

    llm = LocalLLM(
        model_name=settings.llm_model,
        max_new_tokens=settings.max_new_tokens
    )

    rag_chain = RAGChain(
        chroma_store=chroma_store,
        llm=llm,
        top_k=5
    )

    with DATASET_PATH.open(
        "r",
        encoding="utf-8"
    ) as file:

        dataset = json.load(file)

    results = []

    for item in dataset:

        question = item["question"]

        print(f"\nEvaluating: {question}")

        start_time = time.perf_counter()

        response = rag_chain.invoke(question)

        latency = time.perf_counter() - start_time

        results.append({
            "question": question,

            "expected_files": json.dumps(
                item["expected_files"]
            ),

            "answer": response["answer"],

            "sources": json.dumps(
                response["sources"]
            ),

            "latency_seconds": round(latency, 3),

            "supported_claims": "",
            "total_claims": "",
            "answer_relevancy": "",
            "notes": ""
        })

    RESULTS_PATH.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    with RESULTS_PATH.open(
        "w",
        newline="",
        encoding="utf-8-sig"
    ) as file:

        writer = csv.DictWriter(
            file,
            fieldnames=list(results[0].keys())
        )

        writer.writeheader()
        writer.writerows(results)

    print(f"Results saved to: {RESULTS_PATH}")


if __name__ == "__main__":
    main()