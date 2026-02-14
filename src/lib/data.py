import pandas as pd

from . import config

class ConceptDatabase:
    @property
    def size(self) -> int:
        return len(self.df)
    
    def __init__(self, path: str = config.DATABASE_PATH) -> None:
        self.df: pd.DataFrame = pd.read_csv(path)
        self.path = path
        # Drop concepts that were generated automatically to keep the study set curated
        if "source" in self.df.columns:
            self.df = self.df[self.df["source"] != "generated"].copy()
            self.df.reset_index(drop=True, inplace=True)

    def save(self) -> None:
        self.df.to_csv(self.path, index=False)

    def get_concepts(self, count: int = config.DEFAULT_CONCEPT_COUNT, included_solved: bool = False) -> list[str]:
        if included_solved:
            return self.df["name"].sample(n=count).tolist()
        else:
            return self.df[self.df["solved"] == False]["name"].sample(n=count).tolist()
    
    def get_all_names(self) -> list[str]:
        return sorted(self.df["name"].unique().tolist())

    def get_unique_sources(self) -> list[str]:
        return sorted(self.df["source"].astype(str).unique().tolist())

    def get_filtered_names(self, source_filter: str = "All", status_filter: str = "All") -> list[str]:
        df = self.df.copy()
        
        if source_filter and source_filter != "All":
            df = df[df["source"] == source_filter]
            
        if status_filter == "Solved":
            df = df[df["solved"] == True]
        elif status_filter == "Unsolved":
            df = df[df["solved"] == False]
            
        return sorted(df["name"].unique().tolist())
        
    def mark_solved(self, name: str, solved: bool = True) -> None:
        if name not in self.df["name"].values:
            return
        self.df.loc[self.df["name"] == name, "solved"] = solved

    def add_concept(self, name: str, source: str, explanation: str = '') -> None:
        if source == "generated":
            return
        new_entry = pd.DataFrame(
            [[self.get_last_id() + 1, name, explanation, source, False]],
            columns=["id", "name", "explanation", "source", "solved"]
        )
        if name in self.df["name"].values:
            return
        self.df = pd.concat([self.df, new_entry], ignore_index=True)
        
    def get_explanation(self, name: str) -> str:
        row = self.df[self.df["name"] == name]
        if row.empty:
            raise ValueError(f"Concept '{name}' not found in database.")
        return row.iloc[0]["explanation"]
    
    def get_source(self, name: str) -> str:
        row = self.df[self.df["name"] == name]
        if row.empty:
            raise ValueError(f"Concept '{name}' not found in database.")
        return row.iloc[0]["source"]
    
    def get_last_id(self) -> int:
        if self.df.empty:
            return 0
        return self.df.index[-1]
        
DATABASE = ConceptDatabase()