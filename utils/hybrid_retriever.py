from langchain_huggingface import HuggingFaceEmbeddings
from langchain_community.retrievers import BM25Retriever
from langchain_chroma import Chroma
from utils import get_vector_retriever, get_huggingface_embedding
from config import CHROMA_DB_PATH, CHROMA_COLLECTION_NAME, SEARCH_K
from typing import List

class HybridRetriever():
    def __init__(self, 
                 vector_retriever,
                 bm25_retriever
                ):
        self.vector_retriever = vector_retriever
        self.bm25_retriever = bm25_retriever

    def merge_docs(self, *doc_lists):
        """
        Merge docs retrieve by BM25 Retriever and Chroma Retriever
        """
        seen = set()
        merged = []

        for docs in doc_lists:
            for d in docs:
                key = (d.page_content, frozenset(d.metadata.items()))
                if key not in seen:
                    seen.add(key)
                    merged.append(d)

        return merged

    def retrieve(self, query: str):
        """
        Retrieve docs
        """
        vectordb_results = self.vector_retriever.invoke(query)
        bm25_results = self.bm25_retriever.invoke(query)

        merge_results = self.merge_docs(vectordb_results, bm25_results)
        final_results = "\n\n".join([result.page_content for result in merge_results])
        print(final_results)

        return final_results
    
    def set_k(self, k):
        """
        Set the number of docs to retrieve for each retriever
        """
        print(k)
        self.vector_retriever = get_vector_retriever(
            embedding_func=get_huggingface_embedding(),
            persist_dir=CHROMA_DB_PATH,
            collection_name=CHROMA_COLLECTION_NAME,
            vector_k=k
        )
        self.bm25_retriever.k = k

