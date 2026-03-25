from load_data import *
from agent import *
from langchain_text_splitters import MarkdownHeaderTextSplitter
from utils import get_huggingface_embedding, get_vector_retriever
from langchain_community.retrievers import BM25Retriever
from config import JSON_SCHEMA_PATH
import json

# if os.path.exists(DB_DIR) == False:
#     schema_context = infer_schema_all()
#     agent = SchemaAgent()
#     result = agent.recommend(schema_context)

#     json_string = json.dumps(result, indent=2)

#     with open("./data.json", "w") as f:
#         f.write(json_string)


#     result_json = json.loads(result)
#     metadata_list = result_json["tables"]

#     # create doc and chunking
#     headers = [("##", "table")]
#     splitter = MarkdownHeaderTextSplitter(headers)

#     markdown = prepare_doc(metadata_list)
#     chunks = split_chunks(splitter, markdown)

#     load_docs_to_chroma(chunks)

#     # create tables and insert data
#     for metadata in metadata_list:
#         create_table(metadata)

#     load_data()

# Load schema data to construct retrievers
print(JSON_SCHEMA_PATH)
with open(JSON_SCHEMA_PATH, "r") as f:
    result_json = json.load(f)

metadata_list = result_json["tables"]

# create doc and chunking
headers = [("##", "table")]
splitter = MarkdownHeaderTextSplitter(headers)

markdown = prepare_doc(metadata_list)
chunks = split_chunks(splitter, markdown)


# Main
vector_retriever = get_vector_retriever(
    embedding_func=get_huggingface_embedding(),
    persist_dir=CHROMA_DB_PATH,
    collection_name=CHROMA_COLLECTION_NAME,
    vector_k=SEARCH_K
)

bm25_retriever = BM25Retriever.from_documents(
    chunks,
    k=SEARCH_K
)

hybrid_retriever = HybridRetriever(
    vector_retriever=vector_retriever,
    bm25_retriever=bm25_retriever
)

graph = Workflow(
    retriever=hybrid_retriever,
    db_uri=SQLITE_DB_URL
)

compiled_graph = graph.build()

if __name__ == "__main__":
    __all__ = ["compiled_graph"]
