"""Data loading, normalization, and filter helpers for the Streamlit app."""

from __future__ import annotations

import os
from pathlib import Path
from typing import Iterable

from huggingface_hub import hf_hub_download

import numpy as np
import pandas as pd


REQUIRED_COLUMNS = [
    "name",
    "location",
    "cuisines",
    "rest_type",
    "rate",
    "votes",
    "approx_cost_for_two_people",
    "online_order",
    "book_table",
]


def find_project_root(start: Path | None = None) -> Path:
    """Find the project folder from the current location or this module."""
    candidates: list[Path] = []
    if start is not None:
        candidates.extend([start.resolve(), *start.resolve().parents])
    module_path = Path(__file__).resolve()
    candidates.extend([module_path.parent, *module_path.parents])
    for candidate in candidates:
        if (candidate / "data" / "zomato_cleaned.csv").is_file():
            return candidate
    raise FileNotFoundError(
        "Could not find data/zomato_cleaned.csv. Put dashboard/ inside the project folder."
    )



def load_listings(csv_path: str) -> pd.DataFrame:
    """Load dashboard data locally or download it from Hugging Face."""

    path = Path(csv_path)

    # Use the local CSV when available.
    if path.is_file():
        dataset_path = path
    else:
        # Read the Hugging Face token from deployment secrets.
        token = os.getenv("HF_TOKEN")

        if not token:
            try:
                import streamlit as st
                token = st.secrets["HF_TOKEN"]
            except (ImportError, KeyError, FileNotFoundError):
                token = None

        # Download the dataset when the local CSV is unavailable.
        dataset_path = Path(
            hf_hub_download(
                repo_id="anusha-perumalla/zomato-bengaluru-restaurant-data",
                filename="data/zomato_cleaned.csv",
                repo_type="dataset",
                token=token,
            )
        )

    pieces = pd.read_csv(
        dataset_path,
        usecols=REQUIRED_COLUMNS,
        chunksize=10_000,
        low_memory=False,
        encoding="utf-8",
    )

    data = pd.concat(pieces, ignore_index=True)

    for column in ("rate", "votes", "approx_cost_for_two_people"):
        data[column] = pd.to_numeric(data[column], errors="coerce")

    data.loc[~data["rate"].between(0, 5), "rate"] = np.nan
    data.loc[data["votes"] < 0, "votes"] = np.nan
    data.loc[
        data["approx_cost_for_two_people"] < 0,
        "approx_cost_for_two_people"
    ] = np.nan

    data.insert(0, "_listing_id", np.arange(len(data), dtype=np.int64))

    for column in ("online_order", "book_table"):
        canonical = data[column].astype("string").str.strip().str.casefold()
        data[column] = canonical.map({"yes": "Yes", "no": "No"})

    for column in ("name", "location", "cuisines", "rest_type"):
        data[column] = data[column].map(
            lambda value: value.strip() if isinstance(value, str) else value
        )

    return data


def available_cuisine_labels(data: pd.DataFrame) -> list[str]:
    """Return sorted cuisine labels; a multi-cuisine listing stays one row."""
    labels: set[str] = set()
    for value in data["cuisines"].dropna():
        labels.update(label.strip() for label in str(value).split(",") if label.strip())
    return sorted(labels, key=str.casefold)


def filter_listings(
    data: pd.DataFrame,
    *,
    locations: Iterable[str] = (),
    cuisines: Iterable[str] = (),
    rating_range: tuple[float, float] | None = None,
    include_missing_rating: bool = True,
    cost_range: tuple[float, float] | None = None,
    include_missing_cost: bool = True,
    online_order: str = "All",
    book_table: str = "All",
) -> pd.DataFrame:
    """Apply sidebar filters while retaining one row per listing.

    A cuisine match uses any selected label; no row explosion is used for
    filtering or total-listing counts.
    """
    mask = pd.Series(True, index=data.index)

    locations = list(locations)
    if locations:
        mask &= data["location"].isin(locations)

    cuisines = set(cuisines)
    if cuisines:
        cuisine_match = data["cuisines"].fillna("").map(
            lambda value: bool(cuisines.intersection(
                label.strip() for label in str(value).split(",") if label.strip()
            ))
        )
        mask &= cuisine_match

    if rating_range is not None:
        low, high = rating_range
        in_rating_range = data["rate"].between(low, high, inclusive="both")
        if include_missing_rating:
            in_rating_range |= data["rate"].isna()
        mask &= in_rating_range

    if cost_range is not None:
        low, high = cost_range
        in_cost_range = data["approx_cost_for_two_people"].between(
            low, high, inclusive="both"
        )
        if include_missing_cost:
            in_cost_range |= data["approx_cost_for_two_people"].isna()
        mask &= in_cost_range

    for column, selection in (("online_order", online_order), ("book_table", book_table)):
        if selection in ("Yes", "No"):
            mask &= data[column].eq(selection)
        elif selection == "Unknown":
            mask &= data[column].isna()

    return data.loc[mask].copy()


def explode_labels(data: pd.DataFrame, column: str, label_name: str) -> pd.DataFrame:
    """Build distinct listing-label pairs for multi-valued text columns."""
    pairs = data[["_listing_id", column]].dropna().copy()
    if pairs.empty:
        return pd.DataFrame(columns=["_listing_id", label_name])
    pairs[label_name] = pairs[column].astype(str).str.split(",")
    pairs = pairs.explode(label_name)
    pairs[label_name] = pairs[label_name].astype(str).str.strip()
    pairs = pairs.loc[pairs[label_name].ne(""), ["_listing_id", label_name]]
    return pairs.drop_duplicates(["_listing_id", label_name], ignore_index=True)


def grouped_label_metrics(
    data: pd.DataFrame,
    source_column: str,
    label_name: str,
    *,
    min_rated_listings: int = 1,
) -> pd.DataFrame:
    """Count listings and average ratings per component label."""
    pairs = explode_labels(data, source_column, label_name)
    if pairs.empty:
        return pd.DataFrame(columns=[label_name, "listing_count", "rated_count", "average_rating"])

    metrics = pairs.merge(
        data[["_listing_id", "rate"]], on="_listing_id", how="left", validate="many_to_one"
    )
    result = (
        metrics.groupby(label_name, dropna=False)
        .agg(
            listing_count=("_listing_id", "nunique"),
            rated_count=("rate", "count"),
            average_rating=("rate", "mean"),
        )
        .reset_index()
    )
    return result.loc[result["rated_count"] >= min_rated_listings].copy()


def availability_metrics(data: pd.DataFrame, column: str) -> pd.DataFrame:
    """Return Yes/No/Unknown listing counts and percentages."""
    values = data[column].fillna("Unknown")
    counts = values.value_counts().reindex(["Yes", "No", "Unknown"], fill_value=0)
    total = int(counts.sum())
    return pd.DataFrame({
        "availability": counts.index,
        "listing_count": counts.values,
        "percent": (counts.values / total * 100) if total else np.zeros(len(counts)),
    })


def price_band(value: float | int | None) -> str:
    """Assign transparent dashboard price bands; missing stays Unknown."""
    if pd.isna(value):
        return "Unknown"
    if value <= 300:
        return "Budget (<= INR 300)"
    if value <= 700:
        return "Mid-range (INR 300-700]"
    return "Premium (> INR 700)"
