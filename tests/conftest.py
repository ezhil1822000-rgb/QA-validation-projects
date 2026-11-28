import pandas as pd
import pytest

@pytest.fixture(scope="session")
def sample_rules():
    return {"required_columns": ["respondent_id", "age", "region"],
            "age": {"minimum": 18, "maximum": 100},
            "region": ["North", "South", "East", "West"]}

@pytest.fixture
def valid_df():
    return pd.DataFrame({"respondent_id":[1, 2, 3],  "age":[23, 32, 18],  "region":["North", "South", "West"]})



