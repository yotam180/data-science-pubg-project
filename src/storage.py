"""Parquet read/write helpers."""

import pandas as pd

from .config import PROCESSED_DIR


def append_parquet(name: str, df: pd.DataFrame):
    """
    Append df to data/processed/{name}.parquet, creating if absent.
    name should be one of: matches, roster, knocks, revives, kills, game_state
    """
    if df.empty:
        return
    path = PROCESSED_DIR / f"{name}.parquet"
    path.parent.mkdir(parents=True, exist_ok=True)
    if path.exists() and path.stat().st_size > 0:
        existing = pd.read_parquet(path)
        pd.concat([existing, df], ignore_index=True).to_parquet(path, index=False)
    else:
        df.to_parquet(path, index=False)


def read_parquet(name: str) -> pd.DataFrame:
    """Read data/processed/{name}.parquet, returning an empty DataFrame if absent."""
    path = PROCESSED_DIR / f"{name}.parquet"
    if not path.exists():
        return pd.DataFrame()
    return pd.read_parquet(path)
