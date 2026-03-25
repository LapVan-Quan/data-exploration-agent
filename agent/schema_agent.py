from utils import get_llm

class SchemaAgent():
    def __init__(self):
        self.llm = get_llm(
            temperature=0.0,
            max_tokens=3000
        )
    
    def get_prompt(self, schema_context: str):
        prompt = f"""
        You are an expert in database schema design and relationship recommendation. 
        Given the following data model that has various models, each includes information about its table name, all columns with its data type, possible primary key and foreign keys but might not correct. 
        Your task is to analyze the model to check if possible primary key and foreign keys are correct or not and fix it, then find appropriate relationships between them. 

        Finally return the schema of all data model and a summary of all relationships between them (in natural language) follows the below JSON structure (only output JSON):
        {{
            “tables”: [
                {{
                    “name”: <name of table>,
                    "description": <description of the table>,
                    “columns”: [
                        {{
                            “name”: <name of column>,
                            “type”: <data type of column>
                        }},
                        ...
                    ],
                    “primary_keys”: [<name of primary key column 1>,...],
                    “foreign_keys”: [ 
                        {{
                            “column”: <name of foreign key column>,
                            “ref_table”: <name of table that references to>,
                            “ref_col”: <name of column that referecnes to>
                        }},
                        ...
                    ]
                }},
                ...
            ]
        }}

        Rules:
        - Only suggest relationships if there is a clear and beneficial reason.
        - Use "MANY_TO_ONE" and "ONE_TO_MANY" instead of "MANY_TO_MANY" relationships.
        - Return empty list for relationships if no good relationships found.
        - Do not include any comment and ```json markdown in the json 
        - The `description` should explain the purpose or context of the `model`

        Here is the information of my data models' schema, pleas analyze it:

        {schema_context}

        """
        return prompt
    
    def recommend(self, schema_context: str):
        prompt = self.get_prompt(schema_context)
        result = self.llm.invoke(prompt)

        return result.content