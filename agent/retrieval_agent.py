from langchain_huggingface import HuggingFaceEmbeddings
from langchain_community.retrievers import BM25Retriever
from langchain_chroma import Chroma
from config import CHROMA_DB_PATH, CHROMA_COLLECTION_NAME
from typing import List
from utils import HybridRetriever

class RetrievalAgent():
    def __init__(self, retriever: HybridRetriever):
        self.retriever = retriever
    
    def retrieve(self, query: str):
        result = self.retriever.retrieve(query)
        return result
        