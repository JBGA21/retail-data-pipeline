from sqlalchemy import text
from data_pipeline.config import DATABASE_CONFIG
from data_pipeline.pipeline import create_db_engine


def test_tables_have_records():

    engine = create_db_engine(DATABASE_CONFIG)

    tables = [
        "departments",
        "categories",
        "customers",
        "products",
        "orders",
        "order_items"
    ]

    try:
        with engine.connect() as connection:

            for table in tables:
                result = connection.execute(
                    text(f"SELECT COUNT(*) FROM `{table}`")
                )

                count = result.scalar()

                assert count > 0, f"Table {table} is empty"

    finally:
        engine.dispose()