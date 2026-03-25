from utils import get_llm
from typing import Dict

class PlotAgent():
    def __init__(self):
        self.llm = get_llm(
            model="qwen-3-235b-a22b-instruct-2507",
            temperature=0.0,
            max_tokens=3000
        )
    
    def get_prompt(self, question: str, data: Dict):
        prompt = f"""
        You are deciding whether a chart should be created to help answer a user's question.

        You are given:
        - The user's question
        - The columns of the result of a SQL query

        Rules:
        - Use only the provided SQL result.
        - Only reference columns that exist in the SQL result.
        - Do NOT write code.
        - Do NOT invent data or columns.
        - Do not include any comment and ```json markdown in the json
        
        CHART DECISION RULE:
            Return NO_PLOT unless the user's question EXPLICITLY asks to visualize data with keywords "Create chart/ visualization, Visualize...".

        If and only if a chart is explicitly requested, return a JSON object with:
        - plot_type: one of ["bar", "line", "pie"]
        - x_label: a column name from the SQL result
        - y_label: a column name from the SQL result
        - title: a short descriptive title

        User question:
        {question}

        Columns from SQL result:
        {data["columns"]}

        Your response must be either:
        - NO_PLOT
        OR
        - A valid JSON object and nothing else.
        """

        return prompt
    
    def generate(self, question: str, data: Dict):
        prompt = self.get_prompt(question, data)
        result = self.llm.invoke(prompt)

        return result.content