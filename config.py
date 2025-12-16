import os
from dotenv import load_dotenv

# Load .env
load_dotenv()

# Vars
DB_AI_MODEL = os.getenv("ai_db_model")
AGGREGATE_AI_MODEL = os.getenv("ai_aggregate_model")
SEMANTIC_AI_MODEL = os.getenv("ai_semantic_model")
DETECT_AI_MODEL = os.getenv("ai_detect_model")
CHAT_URL = "http://localhost:11434/api/chat"
DB_PATH = os.getenv("db_path")
VDB_PATH = os.getenv("vdb_path")