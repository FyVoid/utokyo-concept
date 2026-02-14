import os

# database config
BASE_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
DATABASE_PATH = os.path.join(BASE_DIR, "data", "concepts.csv")
DEFAULT_CONCEPT_COUNT = 4