import logging
import sys

import pandas as pd
from sqlalchemy import create_engine, text
from sqlalchemy.exc import SQLAlchemyError

from .config import DATABASE_CONFIG, CSV_FILES, LOG_FILE


# ---------------------------------------------------------
# 1. Logging configuration
# ---------------------------------------------------------

logging.basicConfig(
    filename=LOG_FILE,
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s",
    force=True
)

logger = logging.getLogger(__name__)


# ---------------------------------------------------------
# 2. Database connection
# ---------------------------------------------------------

def create_db_engine(config):
    """
    Creates a SQLAlchemy engine and validates the database connection.
    """
    try:
        connection_url = (
            f"mysql+mysqlconnector://"
            f"{config['user']}:{config['password']}@"
            f"{config['host']}:{config['port']}/"
            f"{config['database']}"
        )

        engine = create_engine(connection_url, echo=False)

        # Validate actual database connectivity
        with engine.connect() as connection:
            connection.execute(text("SELECT 1"))

        logger.info("Database connection established successfully.")

        return engine

    except SQLAlchemyError:
        logger.exception("Error connecting to the database.")
        raise


# ---------------------------------------------------------
# 3. Extract
# ---------------------------------------------------------

def read_csv(file_path):
    """
    Reads a CSV file and returns a pandas DataFrame.
    """
    try:
        df = pd.read_csv(file_path)

        logger.info(
            "File %s read successfully. Rows: %s",
            file_path.name,
            len(df)
        )

        return df

    except Exception:
        logger.exception("Error reading file %s", file_path)
        raise


# ---------------------------------------------------------
# 4. Transform
# ---------------------------------------------------------

def transform_customers(df):
    """
    Normalizes customer emails and validates mandatory fields.
    """
    df = df.copy()

    df["customer_email"] = df["customer_email"].str.lower()

    required_columns = [
        "customer_fname",
        "customer_lname",
        "customer_email"
    ]

    if df[required_columns].isnull().any().any():
        raise ValueError("Missing mandatory fields in customers.")

    return df


def transform_departments(df):
    """
    Validates department records.
    """
    df = df.copy()

    if df["department_name"].duplicated().any():
        logger.warning("Duplicate department names detected.")

    return df


def transform_categories(df, departments_df):
    """
    Validates category department references.
    """
    df = df.copy()

    valid_ids = set(departments_df["department_id"])

    if not df["category_department_id"].isin(valid_ids).all():
        raise ValueError(
            "Some category_department_id values do not exist in departments."
        )

    return df


def transform_products(df, categories_df):
    """
    Validates product category references.
    """
    df = df.copy()

    valid_ids = set(categories_df["category_id"])

    if not df["product_category_id"].isin(valid_ids).all():
        raise ValueError(
            "Some product_category_id values do not exist in categories."
        )

    return df


def transform_orders(df, customers_df):
    """
    Converts order dates and validates customer references.
    """
    df = df.copy()

    df["order_date"] = pd.to_datetime(
        df["order_date"],
        errors="coerce"
    )

    if df["order_date"].isnull().any():
        raise ValueError("Invalid values detected in order_date.")

    valid_ids = set(customers_df["customer_id"])

    if not df["order_customer_id"].isin(valid_ids).all():
        raise ValueError(
            "Some order_customer_id values do not exist in customers."
        )

    return df


def transform_order_items(df, orders_df, products_df):
    """
    Validates order items and recalculates subtotals.
    """
    df = df.copy()

    valid_order_ids = set(orders_df["order_id"])
    valid_product_ids = set(products_df["product_id"])

    if not df["order_item_order_id"].isin(valid_order_ids).all():
        raise ValueError(
            "Some order_item_order_id values do not exist in orders."
        )

    if not df["order_item_product_id"].isin(valid_product_ids).all():
        raise ValueError(
            "Some order_item_product_id values do not exist in products."
        )

    calculated_subtotal = (
        df["order_item_quantity"] *
        df["order_item_product_price"]
    )

    if not (df["order_item_subtotal"] - calculated_subtotal).abs().le(0.01).all():
        logger.info("Recalculating order_item_subtotal.")
        df["order_item_subtotal"] = calculated_subtotal

    return df


# ---------------------------------------------------------
# 5. Load
# ---------------------------------------------------------

def load_data(engine, table_name, df):
    """
    Loads a DataFrame into a MySQL table.
    """
    try:
        df.to_sql(
            name=table_name,
            con=engine,
            if_exists="append",
            index=False,
            chunksize=1000
        )

        logger.info(
            "Loaded %s records into table %s.",
            len(df),
            table_name
        )

    except Exception:
        logger.exception("Error loading table %s.", table_name)
        raise


# ---------------------------------------------------------
# 6. Main ETL process
# ---------------------------------------------------------

def main():

    engine = None

    try:
        logger.info("Starting Retail ETL pipeline.")

        engine = create_db_engine(DATABASE_CONFIG)

        # Respect foreign key dependencies
        load_order = [
            "departments",
            "categories",
            "customers",
            "products",
            "orders",
            "order_items"
        ]

        dataframes = {}

        # Extract
        logger.info("Starting extraction and transformation.")

        departments_df = read_csv(CSV_FILES["departments"])
        departments_df = transform_departments(departments_df)
        dataframes["departments"] = departments_df

        categories_df = read_csv(CSV_FILES["categories"])
        categories_df = transform_categories(
            categories_df,
            departments_df
        )
        dataframes["categories"] = categories_df

        customers_df = read_csv(CSV_FILES["customers"])
        customers_df = transform_customers(customers_df)
        dataframes["customers"] = customers_df

        products_df = read_csv(CSV_FILES["products"])
        products_df = transform_products(
            products_df,
            categories_df
        )
        dataframes["products"] = products_df

        orders_df = read_csv(CSV_FILES["orders"])
        orders_df = transform_orders(
            orders_df,
            customers_df
        )
        dataframes["orders"] = orders_df

        order_items_df = read_csv(CSV_FILES["order_items"])
        order_items_df = transform_order_items(
            order_items_df,
            orders_df,
            products_df
        )
        dataframes["order_items"] = order_items_df

        # Load
        logger.info("Starting data loading.")

        for table in load_order:
            load_data(
                engine,
                table,
                dataframes[table]
            )

        logger.info("Retail ETL pipeline completed successfully.")

    except Exception:
        logger.exception("Retail ETL pipeline failed.")
        sys.exit(1)

    finally:
        if engine is not None:
            engine.dispose()
            logger.info("Database engine disposed.")


if __name__ == "__main__":
    main()
