"""Clean the Zomato restaurant CSV in bounded-memory chunks.

Run from the project root with: python src/data_cleaning.py
The raw input is read only; cleaned data and a Markdown summary are written
to separate paths.
"""

from __future__ import annotations

import re
from pathlib import Path

import numpy as np
import pandas as pd


PROJECT_ROOT = Path(__file__).resolve().parents[1]
INPUT_PATH = PROJECT_ROOT / "data" / "zomato.csv"
OUTPUT_PATH = PROJECT_ROOT / "data" / "zomato_cleaned.csv"
SUMMARY_PATH = PROJECT_ROOT / "cleaning_summary.md"
CHUNK_SIZE = 10_000  # Reviews make individual CSV rows large; keep chunks modest.


def standardize_column_name(column: str) -> str:
    """Convert source labels to predictable snake_case column names."""
    name = column.strip().lower()
    name = re.sub(r"[^a-z0-9]+", "_", name)
    return name.strip("_")


def clean_chunk(chunk: pd.DataFrame) -> pd.DataFrame:
    """Trim text, normalize key flags, and parse numeric analysis fields."""
    chunk.columns = [standardize_column_name(column) for column in chunk.columns]

    # Strip outer whitespace from all text fields. Long review/menu text is
    # otherwise left intact so useful wording and formatting are preserved.
    text_columns = chunk.select_dtypes(include=["object", "string"]).columns
    for column in text_columns:
        chunk[column] = chunk[column].map(
            lambda value: value.strip() if isinstance(value, str) else value
        )

    # These fields are categorical; collapse repeated internal whitespace to
    # make equivalent labels group together without rewriting review content.
    categorical_columns = [
        "name", "online_order", "book_table", "location", "rest_type",
        "dish_liked", "cuisines", "listed_in_type", "listed_in_city",
    ]
    for column in categorical_columns:
        if column in chunk:
            chunk[column] = chunk[column].str.replace(r"\s+", " ", regex=True)

    # Normalize yes/no case but leave any unexpected source label visible for
    # later review instead of silently converting it to a fabricated value.
    for column in ("online_order", "book_table"):
        if column in chunk:
            chunk[column] = chunk[column].map(
                lambda value: {"yes": "Yes", "no": "No"}.get(
                    value.casefold(), value
                ) if isinstance(value, str) else value
            )

    if "rate" in chunk:
        # Only extract a numeric rating from the source rating field. Values
        # such as NEW or '-' have no numeric score and correctly become NA.
        rating_text = chunk["rate"].astype("string").str.strip()
        extracted = rating_text.str.extract(r"^\s*(\d+(?:\.\d+)?)\s*(?:/\s*5)?\s*$", expand=False)
        rating = pd.to_numeric(extracted, errors="coerce")
        # Reject impossible numeric ratings rather than allowing invalid data
        # into averages; NumPy keeps this validation vectorized.
        valid = np.isfinite(rating.to_numpy(dtype="float64", na_value=np.nan))
        valid &= rating.between(0, 5).fillna(False).to_numpy()
        chunk["rate"] = rating.where(valid, np.nan).astype("float64")

    if "approx_cost_for_two_people" in chunk:
        cost_text = chunk["approx_cost_for_two_people"].astype("string")
        # The source uses commas as thousands separators (for example 1,000).
        cost_text = cost_text.str.replace(",", "", regex=False)
        chunk["approx_cost_for_two_people"] = pd.to_numeric(
            cost_text, errors="coerce"
        ).astype("float64")

    if "votes" in chunk:
        # Keep the source integer type when valid, while coercing malformed
        # values to missing rather than inventing a vote count.
        votes = pd.to_numeric(chunk["votes"], errors="coerce")
        chunk["votes"] = votes.astype("Int64")

    return chunk


def main() -> None:
    if not INPUT_PATH.exists():
        raise FileNotFoundError(f"Raw dataset not found: {INPUT_PATH}")

    # The output is recreated as a derived artifact; the original is never
    # opened for writing. Remove a stale output so headers/rows cannot mix.
    if OUTPUT_PATH.exists():
        OUTPUT_PATH.unlink()

    original_columns: list[str] | None = None
    missing_before: dict[str, int] = {}
    missing_after: dict[str, int] = {}
    source_rows = 0
    output_rows = 0
    exact_duplicates_removed = 0
    exact_hashes: set[int] = set()
    listing_keys: set[tuple[str, str, str]] = set()
    repeated_listing_candidates = 0
    first_output_chunk = True

    for raw_chunk in pd.read_csv(
        INPUT_PATH, chunksize=CHUNK_SIZE, low_memory=False, encoding="utf-8"
    ):
        if original_columns is None:
            original_columns = list(raw_chunk.columns)

        source_rows += len(raw_chunk)
        for column, count in raw_chunk.isna().sum().items():
            missing_before[column] = missing_before.get(column, 0) + int(count)

        # Hash the complete raw row before normalization. Only byte-value
        # equivalents across every field qualify for removal; a matching name
        # or address alone is never used to discard a possible branch.
        row_hashes = pd.util.hash_pandas_object(
            raw_chunk, index=False, categorize=True
        ).to_numpy()
        keep_mask = np.ones(len(raw_chunk), dtype=bool)
        for index, row_hash in enumerate(row_hashes):
            value = int(row_hash)
            if value in exact_hashes:
                keep_mask[index] = False
                exact_duplicates_removed += 1
            else:
                exact_hashes.add(value)
        raw_chunk = raw_chunk.loc[keep_mask].copy()

        cleaned = clean_chunk(raw_chunk)
        for column, count in cleaned.isna().sum().items():
            missing_after[column] = missing_after.get(column, 0) + int(count)

        # Repeated normalized name + address + location values are counted as
        # review candidates, not removed: shared premises/branches and multiple
        # listings need business rules before deciding they are duplicates.
        for name, address, location in zip(
            cleaned["name"], cleaned["address"], cleaned["location"]
        ):
            if not all(isinstance(value, str) and value for value in (name, address, location)):
                continue
            key = (name.casefold(), address.casefold(), location.casefold())
            if key in listing_keys:
                repeated_listing_candidates += 1
            else:
                listing_keys.add(key)

        cleaned.to_csv(
            OUTPUT_PATH,
            mode="w" if first_output_chunk else "a",
            header=first_output_chunk,
            index=False,
            encoding="utf-8",
            na_rep="",
        )
        first_output_chunk = False
        output_rows += len(cleaned)

    if original_columns is None:
        raise ValueError("The input CSV contains no data/header rows.")

    final_columns = [standardize_column_name(column) for column in original_columns]
    # Re-read the derived CSV in chunks for schema/type/range checks. This
    # validates the actual serialized artifact without loading it all at once.
    validated_rows = 0
    validated_dtypes: dict[str, str] | None = None
    for check_chunk in pd.read_csv(
        OUTPUT_PATH, chunksize=CHUNK_SIZE, low_memory=False, encoding="utf-8"
    ):
        if list(check_chunk.columns) != final_columns:
            raise ValueError("Output column names or order do not match the expected schema.")
        current_dtypes = {name: str(dtype) for name, dtype in check_chunk.dtypes.items()}
        if validated_dtypes is None:
            validated_dtypes = current_dtypes
        elif current_dtypes != validated_dtypes:
            raise TypeError("Output dtypes changed between chunks.")
        if not pd.api.types.is_float_dtype(check_chunk["rate"]):
            raise TypeError("Cleaned rate column is not floating point.")
        if check_chunk["rate"].dropna().between(0, 5).eq(False).any():
            raise ValueError("Cleaned rating falls outside the range 0–5.")
        if not pd.api.types.is_numeric_dtype(check_chunk["approx_cost_for_two_people"]):
            raise TypeError("Cleaned cost column is not numeric.")
        if not pd.api.types.is_integer_dtype(check_chunk["votes"]):
            raise TypeError("Votes column is not an integer type.")
        for flag in ("online_order", "book_table"):
            unexpected = ~check_chunk[flag].dropna().isin(["Yes", "No"])
            if unexpected.any():
                raise ValueError(f"Unexpected values remain in {flag}.")
        validated_rows += len(check_chunk)

    if validated_rows != output_rows:
        raise ValueError(
            f"Output row count mismatch: wrote {output_rows}, reread {validated_rows}."
        )
    if validated_dtypes is None:
        raise ValueError("The cleaned output has no data rows to validate.")

    dtype_table = "\n".join(
        f"| `{column}` | `{validated_dtypes[column]}` |" for column in final_columns
    )
    # Write a transparent, reproducible summary with counts collected during
    # the same bounded-memory pass that produced the output file.
    missing_table = "\n".join(
        f"| `{standardize_column_name(column)}` | {missing_before.get(column, 0):,} | "
        f"{missing_after.get(standardize_column_name(column), 0):,} |"
        for column in original_columns
    )
    summary = f"""# Data Cleaning Summary

## Dataset size

- Original: **{source_rows:,} rows × {len(original_columns)} columns**.
- Cleaned: **{output_rows:,} rows × {len(final_columns)} columns**.
- The CSV was processed in chunks of {CHUNK_SIZE:,} rows. The raw file was read only and was not changed.

## Missing values

Counts below compare values parsed as missing in the source with missing values in the cleaned output. Converting `NEW`/unavailable/invalid ratings to numeric missing values increases the missing count for `rate` where applicable.

| Column | Before | After |
|---|---:|---:|
{missing_table}

Missing restaurant attributes were retained as missing rather than filled with guesses. This is especially important for `dish_liked`, which is absent for many listings. No columns were dropped.

## Duplicate handling

- Removed **{exact_duplicates_removed:,}** rows only when every source field matched a previously seen row (full-row hash, before text normalization).
- Found **{repeated_listing_candidates:,}** later rows sharing normalized restaurant name, address, and location with another row. These are reported as review candidates and retained, since this combination does not prove that a branch/listing is illegitimate.

## Transformations

- Standardized all column names to lowercase snake_case, for example `approx_cost(for two people)` → `approx_cost_for_two_people` and `listed_in(city)` → `listed_in_city`.
- Trimmed leading/trailing whitespace from text fields; collapsed repeated whitespace in categorical labels while preserving the content of reviews and menu fields.
- Normalized `online_order` and `book_table` values to `Yes`/`No` when the source value was a case variation of those labels.
- Parsed `rate` into a numeric `float64` rating from 0 to 5. `NEW`, unavailable, malformed, and out-of-range values are represented as missing (`NaN`).
- Removed commas from `approx_cost_for_two_people` and converted it to numeric `float64`; unavailable or malformed values remain missing.
- Converted `votes` to Pandas nullable integer (`Int64`) to preserve integer counts and support missing values if encountered.
- Preserved all source columns, including large `reviews_list` and `menu_item` fields.

## Validation

- Cleaned output contains {len(final_columns)} columns with standardized names and {output_rows:,} retained rows.
- Ratings were constrained to the numeric range 0–5; costs are numeric; votes are integer-valued. The CSV rereads `votes` as `int64` because no vote values are missing.
- Every output chunk was reread to confirm column order, stable inferred dtypes, row count, numeric ranges, and normalized flag values.

| Cleaned column | CSV dtype on reread |
|---|---|
{dtype_table}
- Output path: `data/zomato_cleaned.csv`.
"""
    SUMMARY_PATH.write_text(summary, encoding="utf-8")
    print(f"Original rows: {source_rows:,}; columns: {len(original_columns)}")
    print(f"Cleaned rows: {output_rows:,}; columns: {len(final_columns)}")
    print(f"Exact duplicate rows removed: {exact_duplicates_removed:,}")
    print(f"Repeated listing candidates retained: {repeated_listing_candidates:,}")
    print(f"Wrote: {OUTPUT_PATH}")
    print(f"Wrote: {SUMMARY_PATH}")


if __name__ == "__main__":
    main()
