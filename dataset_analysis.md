# Zomato Dataset Inspection

## Scope and method

Inspected `data/zomato.csv` (574,072,999 bytes, about 547 MiB) using Pandas 2.3.3. The file was read in 50,000-row chunks; the complete table was not retained in memory.

## Findings

- **Dimensions:** 51,717 data rows × 17 columns (plus the CSV header).
- **Columns:** `url`, `address`, `name`, `online_order`, `book_table`, `rate`, `votes`, `phone`, `location`, `rest_type`, `dish_liked`, `cuisines`, `approx_cost(for two people)`, `reviews_list`, `menu_item`, `listed_in(type)`, `listed_in(city)`.
- **Inferred types:** `votes` is `int64`; the other 16 columns are read as `object` (text-like). Several of those contain values that should be converted to numeric or categorical types after cleaning.
- **Duplicate records:** No full-row duplicates were detected in the chunked full-row hash scan.

### Sample records

| Name | Location | Online order | Book table | Rate | Votes | Cuisines | Approx. cost for two |
|---|---|---|---|---|---:|---|---:|
| Jalsa | Banashankari | Yes | Yes | 4.1/5 | 775 | North Indian, Mughlai, Chinese | 800 |
| Spice Elephant | Banashankari | Yes | No | 4.1/5 | 787 | Chinese, North Indian, Thai | 800 |
| Grand Village | Basavanagudi | No | No | 3.8/5 | 166 | North Indian, Rajasthani | 600 |

### Missing values

| Column | Missing |
|---|---:|
| `rate` | 7,775 |
| `phone` | 1,208 |
| `location` | 21 |
| `rest_type` | 227 |
| `dish_liked` | 28,078 |
| `cuisines` | 45 |
| `approx_cost(for two people)` | 346 |
| All other columns | 0 |

## Potential cleaning requirements

1. Standardize `rate`: values contain formatting variations such as `4.1/5` and `4.1 /5`; `NEW` is a nonnumeric category, and missing values are present. Preserve the distinction between unrated/new and numeric ratings when parsing.
2. Convert `approx_cost(for two people)` to numeric after removing thousands separators (for example, `1,000`); keep missing values explicit.
3. Normalize categorical flags (`online_order`, `book_table`) and trim/standardize categorical text before grouping.
4. Decide how to handle missing values by use case. `dish_liked` is absent in over half the rows; avoid treating it as a required field for general restaurant analysis. The missing contact/location/type/cuisine/cost fields are much less common.
5. Treat `cuisines`, `rest_type`, and similar comma-separated fields deliberately (keep as labels or split/explode for cuisine/type-level analysis).
6. `reviews_list` and `menu_item` are large nested-looking text fields; parse only if review/menu analysis is in scope. The review sample also shows mojibake/encoding artifacts, so validate text encoding before sentiment analysis.
7. Recheck uniqueness after defining the analysis grain (restaurant versus listing/location); the file has no detected byte-value row duplicates, but that does not establish a unique restaurant key.

## Recommended next steps

1. Preserve this CSV as the raw source and build a separate cleaned, analysis-ready dataset.
2. Profile rating and cost values and validate conversion rules, then document null handling and the intended row grain.
3. Create derived fields for numeric rating, normalized cost, and consistent order/table flags; retain raw fields where traceability matters.
4. Start business analysis with restaurant counts, ratings/votes, cost bands, cuisines, locations, and online-order/table-booking availability. Defer parsing reviews/menu text until a specific question requires it.
5. Build the dashboard only after the cleaned fields and key metrics have been validated.
