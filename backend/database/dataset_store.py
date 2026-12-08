from threading import Lock
from uuid import uuid4

import pandas as pd


_datasets = {}
_lock = Lock()


def store_dataset(df: pd.DataFrame) -> str:
    dataset_id = str(uuid4())
    with _lock:
        _datasets[dataset_id] = df.copy()
    return dataset_id


def get_dataset(dataset_id: str):
    with _lock:
        return _datasets.get(dataset_id)
