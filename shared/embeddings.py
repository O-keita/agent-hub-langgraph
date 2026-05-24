from langchain_huggingface import HuggingFaceEmbeddings
import os, dotenv

dotenv.load_dotenv()

_embeddings_instance = None


def get_embeddings() -> HuggingFaceEmbeddings:
    global _embeddings_instance

    if _embeddings_instance is None:
        model_name = os.getenv("EMBEDDING_MODEL", "sentence-transformers/all-MiniLM-L6-v2")
        hf_token = os.getenv("HF_TOKEN")
        model_kwargs = {"token": hf_token} if hf_token else {}

        _embeddings_instance = HuggingFaceEmbeddings(
            model_name=model_name,
            model_kwargs=model_kwargs,
        )

    return _embeddings_instance

