import pandas as pd
from data_pipeline.pipeline import transform_customers

def test_transform_customers_lowercase_email():

    df = pd.DataFrame({
        "customer_fname": ["John"],
        "customer_lname": ["Smith"],
        "customer_email": ["JOHN@GMAIL.COM"]
    })

    result = transform_customers(df)

    assert result.loc[0, "customer_email"] == "john@gmail.com"