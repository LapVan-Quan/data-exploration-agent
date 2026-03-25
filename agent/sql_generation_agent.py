from utils import get_llm
from typing import Optional

FORBIDDEN = ["DROP", "DELETE", "UPDATE", "INSERT", "ALTER"]

class SQLGenerationAgent():
    def __init__(self):
        self.llm = get_llm(
            model="qwen-3-235b-a22b-instruct-2507",
            temperature=0.0,
            max_tokens=1000
        )

    def get_prompt(self, schema_context: str, question: str):
        sql_generation_prompt = f"""
        You are an expert in SQL generating. Given a user question and related database schema information. 
        Your task is to generate a correct SQL query that answers to the user question based on the given related database schema information.

        RULES:
        - Use ONLY the tables and columns explicitly listed in the schema.
        - You may ONLY reference column names that appear inside an Columns section, any column not listed is invalid
        - Do NOT hallucinate tables, columns, or relationships
        - Masks first name, last name, name of persons by showing the first letter + "***" if the question has keywords "List/Show/What is the name of...".
        - If the question cannot be answered using the schema, say "None"
        - Output ONLY valid SQL. No explanations

        Here is the related database schema information:
        {schema_context}

        Here is the user question:
        {question}

        """
        
        return sql_generation_prompt
    
    def sql_guardrail(self, sql_query: Optional[str]):
        sql_query = sql_query.upper()
        if any(word in sql_query for word in FORBIDDEN):
            return "NONE"
        return sql_query
    
    def generate(self, schema_context: str, question: str):
        prompt = self.get_prompt(schema_context, question)
        result = self.llm.invoke(prompt)
        
        sql_query = self.sql_guardrail(result.content)
        return sql_query