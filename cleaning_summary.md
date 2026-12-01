# Data Cleaning Summary

## Dataset size

- Original: **51,717 rows × 17 columns**.
- Cleaned: **51,717 rows × 17 columns**.
- The CSV was processed in chunks of 10,000 rows. The raw file was read only and was not changed.

## Missing values

Counts below compare values parsed as missing in the source with missing values in the cleaned output. Converting `NEW`/unavailable/invalid ratings to numeric missing values increases the missing count for `rate` where applicable.

| Column | Before | After |
|---|---:|---:|
| `url` | 0 | 0 |
| `address` | 0 | 0 |
| `name` | 0 | 0 |
| `online_order` | 0 | 0 |
| `book_table` | 0 | 0 |
| `rate` | 7,775 | 10,052 |
| `votes` | 0 | 0 |
| `phone` | 1,208 | 1,208 |
| `location` | 21 | 21 |
| `rest_type` | 227 | 227 |
| `dish_liked` | 28,078 | 28,078 |
| `cuisines` | 45 | 45 |
| `approx_cost_for_two_people` | 346 | 346 |
| `reviews_list` | 0 | 0 |
| `menu_item` | 0 | 0 |
| `listed_in_type` | 0 | 0 |
| `listed_in_city` | 0 | 0 |

Missing restaurant attributes were retained as missing rather than filled with guesses. This is especially important for `dish_liked`, which is absent for many listings. No columns were dropped.

## Duplicate handling

- Removed **0** rows only when every source field matched a previously seen row (full-row hash, before text normalization).
- Found **39,182** later rows sharing normalized restaurant name, address, and location with another row. These are reported as review candidates and retained, since this combination does not prove that a branch/listing is illegitimate.

## Transformations

- Standardized all column names to lowercase snake_case, for example `approx_cost(for two people)` → `approx_cost_for_two_people` and `listed_in(city)` → `listed_in_city`.
- Trimmed leading/trailing whitespace from text fields; collapsed repeated whitespace in categorical labels while preserving the content of reviews and menu fields.
- Normalized `online_order` and `book_table` values to `Yes`/`No` when the source value was a case variation of those labels.
- Parsed `rate` into a numeric `float64` rating from 0 to 5. `NEW`, unavailable, malformed, and out-of-range values are represented as missing (`NaN`).
- Removed commas from `approx_cost_for_two_people` and converted it to numeric `float64`; unavailable or malformed values remain missing.
- Converted `votes` to Pandas nullable integer (`Int64`) to preserve integer counts and support missing values if encountered.
- Preserved all source columns, including large `reviews_list` and `menu_item` fields.

## Validation

- Cleaned output contains 17 columns with standardized names and 51,717 retained rows.
- Ratings were constrained to the numeric range 0–5; costs are numeric; votes are integer-valued. The CSV rereads `votes` as `int64` because no vote values are missing.
- Every output chunk was reread to confirm column order, stable inferred dtypes, row count, numeric ranges, and normalized flag values.

| Cleaned column | CSV dtype on reread |
|---|---|
| `url` | `object` |
| `address` | `object` |
| `name` | `object` |
| `online_order` | `object` |
| `book_table` | `object` |
| `rate` | `float64` |
| `votes` | `int64` |
| `phone` | `object` |
| `location` | `object` |
| `rest_type` | `object` |
| `dish_liked` | `object` |
| `cuisines` | `object` |
| `approx_cost_for_two_people` | `float64` |
| `reviews_list` | `object` |
| `menu_item` | `object` |
| `listed_in_type` | `object` |
| `listed_in_city` | `object` |
- Output path: `data/zomato_cleaned.csv`.
