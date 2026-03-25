from langchain_openai import ChatOpenAI
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_chroma import Chroma
from typing import Any
from config import CEREBRAS_API_KEY, API_URL


def get_llm(model: str = "llama-3.3-70b", 
            temperature: float = 0.0, 
            max_tokens: int = 10):
    """
    Get LLM model
    """
    model = ChatOpenAI(
        model=model,
        api_key=CEREBRAS_API_KEY,
        base_url=API_URL,
        temperature=temperature,
        max_tokens=max_tokens
    )

    return model

def get_huggingface_embedding(model_name: str = "sentence-transformers/all-MiniLM-L6-v2"):
    """
    Get the Hugging Face embedding function
    """
    embedding_func = HuggingFaceEmbeddings(
        model_name=model_name,
        encode_kwargs={
            "normalize_embeddings": True
        }
    )
    
    return embedding_func

def get_vector_retriever(embedding_func: Any,
                         persist_dir: str, 
                         collection_name: str, 
                         vector_k: int
                        ):
    vector_retriever = Chroma(
        embedding_function=embedding_func,
        persist_directory=persist_dir,
        collection_name=collection_name
    ).as_retriever(
        search_kwargs={
                "k": vector_k
            }
    )

    return vector_retriever
