from typing import TypedDict, Optional, Dict, List

"""
Data models
"""
class Table(TypedDict):
    name: str
    columns: List[Dict]
    primary_key: Optional[str]
    foreign_keys: Optional[List[Dict]]

"""
Table Builder
"""
class SchemaDocBuilder:
    def __init__(self, name: str):
        self.table: Table = {
            "name": name,
            "description": None,
            "columns": [],
            "primary_keys": [],
            "foreign_keys": [],
            "samples": None
        }
        #self.columns = []

    def from_dict(self, table: Dict):
        self.table = table

    def add_column(self, col: Dict):
        self.table["columns"].append(col)

    def set_primary_key(self, pk: str):
        self.table["primary_keys"].append(pk)

    def add_foreign_key(self, fk: Dict):
        self.table["foreign_keys"].append(fk)

    def add_sample(self, sample: str):
        self.table["samples"] = sample

    def add_description(self, description: str):
        self.table["description"] = description

    def get_json(self):
        return self.table

    def build(self) -> str:
        # cols: str = ", ".join([
        #                 f"{col['name']}"
        #                 for col in self.table["columns"]
        #             ])
        
        # pk_cols: str = ",".join([
        #                 f"{pk}" for pk in self.table["primary_keys"]
        #             ])

        cols: str = "\n".join([
                        f"- {col['name']} ({col['type']})"
                        for col in self.table["columns"]
                    ])
        
        pk_cols: str = "\n".join([
                        f"- {pk}" for pk in self.table["primary_keys"]
                    ])

        fk_cols: str = "\n".join([
                        f" - Column {fk['column']} references to the {fk['ref_col']}.{fk['ref_table']}"
                        for fk in self.table["foreign_keys"]
                    ])
        
        template: str = f"""## {self.table['name']} \n""" + \
                        f"""Table: {self.table['name']}\n""" + \
                        f"""Description: {self.table["description"]} \n""" + \
                        """Columns: \n""" + \
                        f"""{cols} \n""" + \
                        """Primary Keys: \n""" + \
                        f"""{pk_cols} \n""" + \
                        """Foreign Keys: \n""" + \
                        f"""{fk_cols if fk_cols else '- None'} \n"""
                        
        if "samples" in self.table:
            template += """Sample: \n""" + \
                        f"""{self.table["samples"]}"""

        return template
