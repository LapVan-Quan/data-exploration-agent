import pandas as pd 
import sqlite3
from config import *
from utils import DatabaseConnector
from sqlalchemy import text, insert, MetaData, Table
from sqlalchemy.exc import SQLAlchemyError
from data_model import TableBuilder, SchemaDocBuilder
from typing import Dict, List
from langchain_chroma import Chroma
from utils import get_huggingface_embedding
import csv

db = DatabaseConnector(SQLITE_DB_URL)
metadata = MetaData()


def infer_sql_type(series: pd.Series) -> str:
    """
    Detects data type
    """
    if pd.api.types.is_integer_dtype(series):
        return "INTEGER"
    elif pd.api.types.is_float_dtype(series):
        return "REAL"
    else:
        return "TEXT"
    

def infer_primary_key(df: pd.DataFrame):
    """
    Detect candidate keys for primary keys
    """
    for col in df.columns:
        if (
            "id" in col.lower()
            and df[col].is_unique
            and not df[col].isnull().any()
        ):
            return col
    return None

def infer_foreign_keys(df, pk, other_tables):
    """
    Detect candidate keys for foreign keys
    """
    fks = []
    for col in df.columns:
        if col != pk:
            for other_name, other_pk, other_df in other_tables:
                if (other_pk 
                    and df[col].isin(other_df[other_pk]).any()
                ):
                    fk = {
                            "column": col,
                            "ref_table": other_name, 
                            "ref_col": other_pk
                        }
                    fks.append(fk)
    return fks
    

def infer_schema_all():
    """
    Make the initial version of database schema
    """
    loaded_tables = []
    for csv in CSV_DIR.glob("*.csv"):
        table_name = csv.stem
        df = pd.read_csv(csv)
        pk = infer_primary_key(df)
        loaded_tables.append((table_name, pk, df))

    schemas = []
    for name, pk, df in loaded_tables:
        builder = TableBuilder(name)
        builder.set_primary_key(pk)

        for col_name in df.columns:
            col_type = infer_sql_type(df[col_name])
            col = {
                    "name": col_name,
                    "type": col_type
                }
            builder.add_column(col)
        
        fks = infer_foreign_keys(df, pk, loaded_tables)
        for fk in fks:
            builder.add_foreign_key(fk)

        sample = df.head(2)
        builder.add_sample(sample)

        schemas.append(builder.build())
        result = "\n\n".join([schema for schema in schemas])

    return result



def create_table(metadata: Dict):
    """
    Create table from metadata
    """
    table_metadata: Dict = {
        "name": metadata["name"],
        "description": metadata["description"],
        "columns": metadata["columns"],
        "primary_keys": metadata["primary_keys"],
        "foreign_keys": metadata["foreign_keys"],
    }
    table_name = table_metadata["name"]
    
    pks = table_metadata["primary_keys"]
    cols = []
    for col in table_metadata["columns"]:
        col_type = col["type"]
        col_name = col["name"]
        col_def = f"{col_name} {col_type}"
        cols.append(col_def)
    
    fks = table_metadata["foreign_keys"]
    add_fk_sqls = []
    if fks:
        for fk in fks:
            add_fk_sql = f"FOREIGN KEY ({fk['column']}) REFERENCES {fk['ref_table']}({fk['ref_col']})"
            add_fk_sqls.append(add_fk_sql)
            
        # create tables
        create_table_sql = f"""
        CREATE TABLE IF NOT EXISTS {table_name} (
            {", ".join(cols)},
            PRIMARY KEY({", ".join(pks)}),
            {", ".join(add_fk_sqls)}
        );
        """
    else:
        # create tables
        create_table_sql = f"""
        CREATE TABLE IF NOT EXISTS {table_name} (
            {", ".join(cols)},
            PRIMARY KEY({", ".join(pks)})
        );
        """
    
    try:
        with db.get_engine().connect() as conn:
            conn.execute(text(create_table_sql))
        print("Table created successfully")
    except SQLAlchemyError as e:
        print(f"Table creation failed: {e}")


def load_data():
    """
    Load data from csv files to database
    """
    for csv_file in CSV_DIR.glob("*.csv"):
        my_table = Table(csv_file.stem, metadata, autoload_with=db.get_engine())

        with open(csv_file, newline="") as f:
            reader = csv.DictReader(f)
            rows = [row for row in reader]
        
        with db.get_engine().begin() as conn:
            conn.execute(text("PRAGMA foreign_keys=OFF;"))
            stmt = insert(my_table).prefix_with("OR IGNORE")
            conn.execute(stmt, rows)
            conn.execute(text("PRAGMA foreign_keys=ON;"))

        print(f"Load data to {csv_file.stem} table")
        
        
def prepare_doc(metadata_list: List):
    """
    Create schema in natural language from metadata
    """
    markdown = ""
    for metadata in metadata_list:
        builder = SchemaDocBuilder("")
        builder.from_dict(metadata)
        to_str = builder.build()
        markdown += to_str + "\n\n"

    return markdown

def split_chunks(splitter, doc: str):
    chunks = splitter.split_text(doc)
    return chunks

def load_docs_to_chroma(chunks: List[str]):
    vector_store = Chroma.from_documents(
            documents=chunks,
            embedding=get_huggingface_embedding(),
            persist_directory=CHROMA_DB_PATH,
            collection_name=CHROMA_COLLECTION_NAME
        )
    
    print("load to vector db for the first time")
    


        