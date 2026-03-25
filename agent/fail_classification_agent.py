from utils import get_llm
from typing import Dict

class FailClassificationAgent():
    def __init__(self):
        self.llm = get_llm(
            model="qwen-3-235b-a22b-instruct-2507",
            temperature=0.0,
            max_tokens=50
        )
    
    def get_prompt(self, query: str, schema_context: str, error_msg: str):
        prompt = f"""
        You are classifying why a SQL query failed.
        Given:
        - The SQL query
        - The database error message
        - Schema context

        Decide the primary failure cause.
        Categories:
        - RETRIEVAL: Missing or incorrect tables, columns, joins, or schema context
        - SYNTAX: Invalid SQL syntax or SQL dialect errors
        - UNKNOWN: Cannot be determined

        Respond with exactly one of:
        RETRIEVAL
        SYNTAX
        UNKNOWN

        SQL query:
        {query}

        SQL error message:
        {error_msg}

        Schema Context:
        {schema_context}

        """

        return prompt
    
    def classify(self, query: str, schema_context: str, error_msg: str):
        prompt = self.get_prompt(query, schema_context, error_msg)
        result = self.llm.invoke(prompt)

        return result.content