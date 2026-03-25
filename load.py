from load_data import *
from agent import *
from langchain_text_splitters import MarkdownHeaderTextSplitter
from utils import get_huggingface_embedding, get_vector_retriever
from langchain_community.retrievers import BM25Retriever
import json

if os.path.exists(DB_DIR) == False:
    schema_context = infer_schema_all()
    agent = SchemaAgent()
    result = agent.recommend(schema_context)

    

    result_json = json.loads(result)
    metadata_list = result_json["tables"]

    with open("schema.json", "w", encoding="utf-8") as f:
        json.dump(result_json, f, indent=4, ensure_ascii=False)

    # create doc and chunking
    headers = [("##", "table")]
    splitter = MarkdownHeaderTextSplitter(headers)

    markdown = prepare_doc(metadata_list)
    chunks = split_chunks(splitter, markdown)

    load_docs_to_chroma(chunks)

    # create tables and insert data
    for metadata in metadata_list:
        create_table(metadata)

    load_data()

else:
    print("Data and datbase schema information are already loaded")