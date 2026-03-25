
from utils import get_llm
from typing import Dict

class SQLCorrectionAgent():
    def __init__(self):
        self.llm = get_llm(
            model="qwen-3-235b-a22b-instruct-2507",
            temperature=0.0,
            max_tokens=1000
        )

    def get_prompt(self, query: str, error_msg: str):
        prompt = f"""
        You are a SQL debugging expert.

         Given:
        - The incorrecct SQL query
        - The database error message
        
        Your task is to fix the syntactically incorrect SQL query and return a correct SQL only.

        The incorrect SQL query:
        {query}

        The SQL error message:
        {error_msg}
        
        """
        return prompt
    
    def correct(self, query: str, error_msg: str):
        prompt = self.get_prompt(query, error_msg)
        answer = self.llm.invoke(prompt)

        return answer.content