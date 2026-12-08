import re

import pandas as pd


def _normal_column_name(column):
    return str(column).strip().lower()


def _find_column(df, query):
    for column in df.columns:
        if _normal_column_name(column) in query.lower():
            return column
    return None


def _find_numeric_column(df, query):
    numeric_columns = df.select_dtypes(include=["number"]).columns
    column = _find_column(df[numeric_columns], query) if len(numeric_columns) else None
    if column is not None:
        return column
    if len(numeric_columns) == 1:
        return numeric_columns[0]
    return None


def answer_dataset_query(df: pd.DataFrame, query: str):
    if df is None or not isinstance(query, str) or not query.strip():
        return None

    query_lower = query.lower().strip()
    numeric_column = _find_numeric_column(df, query_lower)

    if re.search(r"\b(row count|number of rows|how many rows)\b", query_lower):
        return {"operation": "row_count", "value": len(df)}

    if re.search(r"\b(missing values?|null values?|blank values?)\b", query_lower):
        if numeric_column is not None and re.search(r"\bin\b", query_lower):
            return {
                "operation": "missing_count",
                "column": str(numeric_column),
                "value": int(df[numeric_column].isna().sum()),
            }
        return {
            "operation": "missing_values",
            "values": {str(k): int(v) for k, v in df.isna().sum().items()},
            "total": int(df.isna().sum().sum()),
        }

    operations = [
        ("sum", r"\b(sum|total)\b", "sum"),
        ("average", r"\b(average|mean|avg)\b", "mean"),
        ("maximum", r"\b(maximum|max|largest|highest)\b", "max"),
        ("minimum", r"\b(minimum|min|lowest|smallest)\b", "min"),
    ]
    for label, pattern, pandas_method in operations:
        if re.search(pattern, query_lower) and numeric_column is not None:
            value = getattr(df[numeric_column].dropna(), pandas_method)()
            if pd.isna(value):
                return None
            return {
                "operation": label,
                "column": str(numeric_column),
                "value": float(value) if hasattr(value, "item") else value,
            }

    if re.search(r"\b(top|bottom|highest|lowest)\b", query_lower) and numeric_column is not None:
        limit_match = re.search(r"\b(\d+)\b", query_lower)
        limit = int(limit_match.group(1)) if limit_match else 5
        descending = not re.search(r"\bbottom\b", query_lower)
        records = df.nlargest(limit, numeric_column) if descending else df.nsmallest(limit, numeric_column)
        return {
            "operation": "top_rows" if descending else "bottom_rows",
            "column": str(numeric_column),
            "limit": limit,
            "rows": records.where(pd.notnull(records), None).to_dict(orient="records"),
        }

    return None
