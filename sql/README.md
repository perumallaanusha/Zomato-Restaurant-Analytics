# MySQL 8.0 Business Analysis

This module defines a MySQL schema and 22 business queries for the cleaned Zomato listing data. It uses the 17 actual columns in `data/zomato_cleaned.csv` and does not treat a restaurant name, URL, or address as a unique restaurant ID.

## Files

- `01_database_setup.sql` creates the `zomato_analytics` database, a target table, an optional staging table, and a commented large-file import template.
- `02_data_analysis.sql` contains five basic and ten intermediate queries.
- `03_advanced_analysis.sql` contains seven MySQL 8.0 queries using `HAVING`, CTEs, `ROW_NUMBER()`, `RANK()`, `CASE`, and window functions.

Every query is numbered and has a short comment explaining its purpose and how to interpret missing or multi-label values.

## Schema choices

The target table is `restaurant_listings`. `listing_id` is an auto-generated surrogate key assigned during import so every source row can be addressed individually. It is not a restaurant identity supplied by Zomato. No uniqueness constraint is applied to restaurant names, URLs, or addresses, and no listings are deleted by these scripts.

The schema uses `DECIMAL(3,1)` for ratings, `DECIMAL(10,2)` for the approximate cost, `BIGINT UNSIGNED` for votes, text columns for variable/long content, and `utf8mb4` to retain Unicode text. Empty CSV cells are mapped to SQL `NULL` by the provided direct-import template. Optional values are not replaced with zero or guessed labels.

## Import using MySQL Workbench

1. Start MySQL Workbench and connect to the local MySQL 8.0 server.
2. Open `01_database_setup.sql` and execute it. This creates the `zomato_analytics` database, the target table, and the staging table.
3. Enable `LOCAL INFILE` on the MySQL server and in the Workbench connection settings. Reconnect after changing the connection settings.
4. Use the `LOAD DATA LOCAL INFILE` statement provided in `01_database_setup.sql` to import `data/zomato_cleaned.csv` into `restaurant_listings_import`. Review the file path and column mappings before execution.
5. After the import completes, copy the staging records into the target table using the provided `INSERT INTO ... SELECT` statement.

The staging table contains the 17 source CSV columns. The target table generates `listing_id` automatically for each imported row.

The import was successfully completed with **51,717 records** in the target table.

### Alternative import method

MySQL Workbench also provides a Table Data Import Wizard. It can be used as an alternative to the direct import method. Select `restaurant_listings_import` as the destination and verify the CSV headers and UTF-8 encoding before importing.

The cleaned CSV is approximately 574 MB, mainly because of the `reviews_list` and `menu_item` columns. Allow sufficient disk space and time for importing.


## Verify the import

Run these checks in Workbench after loading:

```sql
SELECT COUNT(*) AS listing_rows FROM restaurant_listings;
SELECT COUNT(DISTINCT location) AS known_locations FROM restaurant_listings;
SELECT COUNT(*) AS missing_ratings FROM restaurant_listings WHERE rate IS NULL;
SELECT location, COUNT(*) AS listing_count
FROM restaurant_listings
WHERE location IS NOT NULL
GROUP BY location
ORDER BY listing_count DESC
LIMIT 10;
```

Python inspection of the cleaned file recorded **51,717 rows**, **93 known locations**, and **10,052 missing numeric ratings**. The Python EDA also found **BTM** as the largest location with **5,124 listings**. These are import cross-check targets; they are not claims that this SQL module has already been run.

## Run the analysis

After importing, open and execute `02_data_analysis.sql` for the basic/intermediate analysis, then `03_advanced_analysis.sql`. In Workbench, execute a selected statement with the lightning-bolt button while the cursor is in that statement, or select a statement first. Query Q01 selects every column, including very long text; use a `LIMIT` while testing to avoid a huge result grid.

Query Q02 uses `BTM` as an example. Replace the string with another location to explore it. Cuisine and restaurant-type queries split comma-separated labels. One listing can contribute to multiple labels, and `COUNT(DISTINCT listing_id)` makes each label count a listing at most once. Query Q15 instead uses the single `listed_in_type` field.

## Scope and limitations

- Each input row is treated as a listing; one listing is not guaranteed to equal one distinct business.
- Queries do not merge or drop same-name listings or branches.
- `AVG()` ignores SQL `NULL`; counts alongside averages show the available sample size.
- Yes percentages use known Yes/No flags and report missing flags separately.
- The top-rated query requires at least 100 votes. Location rating summaries require at least 100 rated listings where specified.
- Price-band cutoffs in Q20 are transparent analysis choices, not source-provided categories.
- Rating/vote relationships are descriptive associations and do not establish causation.

## Execution status

**MySQL environment:** MySQL 8.0 running locally through MySQL Workbench.

**Database setup and import:**
- Created the `zomato_analytics` database successfully.
- Created the `restaurant_listings` target table and `restaurant_listings_import` staging table.
- Enabled `LOCAL INFILE` for the MySQL server and Workbench connection.
- Successfully imported the cleaned CSV into the staging table.
- Copied the imported records into the target table.
- Verified that the target table contains **51,717 listings**.

**SQL analysis:**
- `02_data_analysis.sql`: All 15 basic and intermediate queries executed successfully.
- `03_advanced_analysis.sql`: All 7 advanced queries executed successfully.
- **Total: 22 SQL analysis queries completed and verified.**

**Selected analysis results:**
- BTM has 5,124 listings.
- North Indian is the most common cuisine label, with 21,085 listings.
- The average rating across listings with ratings and votes is 3.700.
- Pearson rating-vote correlation: 0.434.

All 22 queries executed successfully in MySQL Workbench without SQL errors.

