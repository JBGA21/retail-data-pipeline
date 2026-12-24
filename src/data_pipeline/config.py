import os
from pathlib import Path

# Project directories
PROJECT_ROOT = Path(__file__).resolve().parents[2]
DATA_DIR = PROJECT_ROOT / "data"
LOG_DIR = PROJECT_ROOT / "logs"

# Create logs directory if it does not exist
LOG_DIR.mkdir(parents=True, exist_ok=True)

# Database configuration
DB_REQUIRED_ENV_VARS = [
    "DB_HOST",
    "DB_PORT",
    "DB_USER",
    "DB_PASSWORD",
    "DB_NAME"
]

missing_vars = [
    var for var in DB_REQUIRED_ENV_VARS
    if not os.environ.get(var)
]

if missing_vars:
    raise EnvironmentError(
        f"Missing database environment variables: {missing_vars}"
    )

DATABASE_CONFIG = {
    "host": os.environ["DB_HOST"],
    "port": int(os.environ["DB_PORT"]),
    "user": os.environ["DB_USER"],
    "password": os.environ["DB_PASSWORD"],
    "database": os.environ["DB_NAME"]
}

# CSV source files
CSV_FILES = {
    "customers": DATA_DIR / "customers.csv",
    "departments": DATA_DIR / "departments.csv",
    "categories": DATA_DIR / "categories.csv",
    "products": DATA_DIR / "products.csv",
    "orders": DATA_DIR / "orders.csv",
    "order_items": DATA_DIR / "order_items.csv"
}

# Logging configuration
LOG_FILE = LOG_DIR / "pipeline.log"