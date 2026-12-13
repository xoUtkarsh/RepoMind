from ragas import SingleTurnSample

from ragas.metrics import (
    IDBasedContextPrecision,
    IDBasedContextRecall
)


async def calculate_metrics(
    retrieved_files: list[str],
    expected_files: list[str]
) -> dict:

    expected = set(expected_files)

    if not expected:
        raise ValueError("Expected files cannot be empty")

    # Remove duplicate file paths while preserving ranking.
    unique_retrieved = list(
        dict.fromkeys(retrieved_files)
    )

    if not unique_retrieved:

        return {
            "precision": 0.0,
            "recall": 0.0,
            "reciprocal_rank": 0.0,
            "hit_rate": 0.0
        }

    sample = SingleTurnSample(
        retrieved_context_ids=unique_retrieved,
        reference_context_ids=list(expected)
    )

    precision = await (
        IDBasedContextPrecision()
        .single_turn_ascore(sample)
    )

    recall = await (
        IDBasedContextRecall()
        .single_turn_ascore(sample)
    )

    reciprocal_rank = 0.0

    for rank, file_path in enumerate(
        retrieved_files,
        start=1
    ):

        if file_path in expected:

            reciprocal_rank = 1 / rank
            break

    hit_rate = float(
        any(
            file_path in expected
            for file_path in retrieved_files
        )
    )

    return {
        "precision": float(precision),
        "recall": float(recall),
        "reciprocal_rank": reciprocal_rank,
        "hit_rate": hit_rate
    }