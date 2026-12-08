import pandas as pd

from backend.services.dataset_query_service import answer_dataset_query


def test_complete_dataset_sum():
    df = pd.DataFrame({
        "Date": ["2026-01-01", "2026-01-02", "2026-01-03"],
        "Sales": [100, 250, 650],
    })

    result = answer_dataset_query(df, "What is the total Sales?")

    assert result["operation"] == "sum"
    assert result["column"] == "Sales"
    assert result["value"] == 1000


def test_complete_dataset_row_count():
    df = pd.DataFrame({"value": range(250)})

    result = answer_dataset_query(df, "How many rows are in this dataset?")

    assert result == {"operation": "row_count", "value": 250}
