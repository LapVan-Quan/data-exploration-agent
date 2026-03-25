from typing import TypedDict, Optional, Dict, List

"""
Data models
"""
class Table(TypedDict):
    name: str
    description: str
    columns: List[Dict]
    primary_keys: Optional[str]
    foreign_keys: Optional[List[Dict]]
    samples: str

"""
Table Builder
"""
class TableBuilder:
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
        cols: str = "\n".join([
                        f"- Column {col['name']} has the type {col['type']}."
                        for col in self.table["columns"]
                    ])
        
        pk_cols: str = "\n".join([
                        f"- {pk}" for pk in self.table["primary_keys"]
                    ])

        fk_cols: str = "\n".join([
                        f" - Column {fk['column']} refers to the {fk['ref_col']} column in the {fk['ref_table']} table."
                        for fk in self.table["foreign_keys"]
                    ])
        
        template: str = f"""## {self.table['name']} \n""" + \
                        f"""{self.table['name']} table \n""" + \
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
