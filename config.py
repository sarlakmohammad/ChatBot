import os
from dotenv import load_dotenv

# Load .env
load_dotenv()

# Vars
DB_AI_MODEL = os.getenv("ai_db_model")
AGGREGATE_AI_MODEL = os.getenv("ai_aggregate_model")
SEMANTIC_AI_MODEL = os.getenv("ai_semantic_model")
DETECT_AI_MODEL = os.getenv("ai_detect_model")
EMBEDDING_MODEL = os.getenv("embedding_model")

BASE_URL = os.getenv("base_url")
CHAT_URL = os.getenv("chat_url")
EMBEDDING_URL = os.getenv("embedding_url")

DB_PATH = os.getenv("db_path")
VDB_PATH = os.getenv("vdb_path")

SQL_CACHE = os.getenv("sql_cache")
EMBEDDING_CACHE = os.getenv("embedding_cache")
COLLECTION_EMBEDDING_CACHE = os.getenv("collection_embedding_cache")
TABLE_SQL_CACHE = os.getenv("table_sql_cache")