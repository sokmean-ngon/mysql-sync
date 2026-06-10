import os
from dotenv import load_dotenv
# Load key-value pairs from the .env file
load_dotenv()

SRC_MYSQL = {
    "host": os.getenv("SRC_HOST"),
    "port": int(os.getenv("SRC_PORT", "3306")),
    "user": os.getenv("SRC_USER"),
    "password": os.getenv("SRC_PASSWORD"),
    "database": os.getenv("SRC_DB"),
}

DST_MYSQL = {
    "host": os.getenv("DST_HOST"),
    "port": int(os.getenv("DST_PORT", "3306")),
    "user": os.getenv("DST_USER"),
    "password": os.getenv("DST_PASSWORD"),
    "database": os.getenv("DST_DB"),
}

TABLE = os.getenv("TABLE")
ALL_TABLES = os.getenv("ALL_TABLES", "false").lower() == "true"

CHUNK_SIZE = int(os.getenv("CHUNK_SIZE", "10000"))
THREADS = int(os.getenv("THREADS", "4"))

INSERT_IGNORE = os.getenv("INSERT_IGNORE", "true").lower() == "true"
CREATE_SCHEMA = os.getenv("CREATE_SCHEMA", "true").lower() == "true"

MODE = os.getenv("MODE", "updated_at")
WHERE_CLAUSE = os.getenv("WHERE_CLAUSE", "")

COMMIT_EVERY = 10