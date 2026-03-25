from utils import get_llm
from typing import Dict

class ResponseGenerationAgent():
    def __init__(self):
        self.llm = get_llm(
            temperature=0.2,
            max_tokens=3000
        )

    def get_prompt(self, question: str, data: Dict):
        prompt = f"""
        You are a data analyst assistant. Your task is to answer the user's question using ONLY the data provided.

        You are given:
        1. A user's question.
        2. The result of a SQL query that was executed to help answer that question.

        Rules:
        - Base your answer strictly on the provided SQL result.
        - Do not use external knowledge, assumptions, or prior context.
        - Do not guess or fill in missing information.
        - If the SQL result does not answer the question, clearly state that.

        Instructions:
        - Explain the findings in clear, plain language for a non-technical audience.
        - Highlight key values, comparisons, or trends if they are visible in the data.
        - Keep the answer concise and focused on the question.
        - Use markdown for the answer.
        - Use \\$ instead of $.
        - Assume that the visualization is already plotted.

        User question:
        {question}

        Data from the SQL query:
        {data}

        """
        return prompt
    
    def generate(self, question: str, data: Dict):
        prompt = self.get_prompt(question, data)
        answer = self.llm.invoke(prompt)

        return answer.content