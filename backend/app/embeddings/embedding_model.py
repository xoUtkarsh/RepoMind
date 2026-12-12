import torch

from langchain_huggingface import HuggingFaceEmbeddings


class EmbeddingModel:

    def __init__(
        self,
        model_name: str = "sentence-transformers/all-MiniLM-L6-v2"
    ):
        self.model_name = model_name

        self.device = (
            "cuda" if torch.cuda.is_available() else "cpu"
        )

        print(f"Loading embedding model: {self.model_name}")
        print(f"Embedding device: {self.device}")

        self.embeddings = HuggingFaceEmbeddings(
            model_name=self.model_name,

            model_kwargs={
                "device": self.device
            },

            encode_kwargs={
                "normalize_embeddings": True,
                "batch_size": 32
            },

            show_progress=True
        )

        print("Embedding model loaded successfully")

    def get_embeddings(self) -> HuggingFaceEmbeddings:

        return self.embeddings