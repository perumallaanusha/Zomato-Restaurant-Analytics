# Zomato SQL Business Analysis Report

## Scope and execution status

The SQL module targets MySQL 8.0 and the actual 17-column cleaned CSV schema. It adds `listing_id` as an import-generated row surrogate; the source does not provide a confirmed unique restaurant ID. Listings and potential branches are retained.

MySQL 8.0.36 and the MySQL80 Windows service are present, but a local `root` connection without credentials was denied. Therefore the database was not created and **none of the SQL queries below are reported as executed in MySQL**. ?Actual result? is marked unavailable except for separately calculated Python EDA cross-checks. The SQL files are statically parsed using the MySQL dialect; the import template follows the MySQL 8.0 `LOAD DATA` statement form.

## Business questions, SQL, and interpretation

### Q01. Display all restaurant listings.

**SQL file:** `sql/02_data_analysis.sql`

**Explanation:** Why: Shows every imported listing and its columns. This can return 51,000+ rows with large review/menu text; use LIMIT while exploring in Workbench.

**SQL query used:**

```sql
SELECT *
FROM restaurant_listings
ORDER BY listing_id;
```

**Actual result:** Not executed in MySQL in this environment; no SQL result is claimed.

**Business interpretation:** Use this for a full audit or export. Because it includes long reviews and menu text, filter columns or add a LIMIT for interactive browsing.

### Q02. Find listings in a selected location.

**SQL file:** `sql/02_data_analysis.sql`

**Explanation:** Why: Replace 'BTM' with the location you want to inspect.

**SQL query used:**

```sql
SELECT listing_id, name, location, rate, votes, cuisines,
       approx_cost_for_two_people, online_order, book_table
FROM restaurant_listings
WHERE location = 'BTM'
ORDER BY rate DESC, votes DESC;
```

**Actual result:** Not executed in MySQL in this environment; no SQL result is claimed.

**Business interpretation:** Compare the actual offerings and service options in one neighborhood before making local recommendations.

### Q03. Find restaurants with ratings above 4.

**SQL file:** `sql/02_data_analysis.sql`

**Explanation:** Why: NULL ratings are naturally excluded by the comparison.

**SQL query used:**

```sql
SELECT listing_id, name, location, rate, votes
FROM restaurant_listings
WHERE rate > 4.0
ORDER BY rate DESC, votes DESC;
```

**Actual result:** Not executed in MySQL in this environment; no SQL result is claimed.

**Business interpretation:** Surface well-rated listings for a chosen minimum; remember that ratings summarize only available numeric ratings.

### Q04. Find listings accepting online orders.

**SQL file:** `sql/02_data_analysis.sql`

**Explanation:** Why: Filtering for Yes excludes NULL and any unknown flag values.

**SQL query used:**

```sql
SELECT listing_id, name, location, rate, online_order
FROM restaurant_listings
WHERE online_order = 'Yes'
ORDER BY location, name;
```

**Actual result:** Not executed in MySQL in this environment; no SQL result is claimed.

**Business interpretation:** Identify listings that offer online ordering. This is useful for digital-channel coverage or partnership analysis.

### Q05. Find listings offering table booking.

**SQL file:** `sql/02_data_analysis.sql`

**Explanation:** Why: Filtering for Yes excludes unavailable flags.

**SQL query used:**

```sql
SELECT listing_id, name, location, rate, book_table
FROM restaurant_listings
WHERE book_table = 'Yes'
ORDER BY location, name;
```

**Actual result:** Not executed in MySQL in this environment; no SQL result is claimed.

**Business interpretation:** Find locations that advertise table booking and compare reservation options by neighborhood.

### Q06. Top 10 locations by listing count.

**SQL file:** `sql/02_data_analysis.sql`

**Explanation:** Why: Missing locations are excluded because they cannot be assigned to an area.

**SQL query used:**

```sql
SELECT location, COUNT(*) AS listing_count
FROM restaurant_listings
WHERE location IS NOT NULL
GROUP BY location
ORDER BY listing_count DESC, location
LIMIT 10;
```

**Actual result:** Not executed in MySQL in this environment; no SQL result is claimed.

**Business interpretation:** Show where the listing data is most concentrated. This describes this dataset, not a complete market census.

### Q07. Average rating for each location.

**SQL file:** `sql/02_data_analysis.sql`

**Explanation:** Why: AVG ignores NULL ratings; rated_listing_count makes the sample size visible.

**SQL query used:**

```sql
SELECT location,
       COUNT(rate) AS rated_listing_count,
       ROUND(AVG(rate), 2) AS average_rating
FROM restaurant_listings
WHERE location IS NOT NULL
GROUP BY location
ORDER BY average_rating DESC, rated_listing_count DESC;
```

**Actual result:** Not executed in MySQL in this environment; no SQL result is claimed.

**Business interpretation:** Compare average customer ratings while checking the rated sample size beside every location.

### Q08. Most popular cuisine labels, splitting comma-separated cuisines.

**SQL file:** `sql/02_data_analysis.sql`

**Explanation:** Why: A listing can have multiple cuisines, so it contributes once to each label. COUNT(DISTINCT listing_id) avoids double-counting a repeated label within one listing. The source cuisine labels do not contain embedded commas.

**SQL query used:**

```sql
WITH RECURSIVE cuisine_split (listing_id, cuisine_label, remaining) AS (
    SELECT listing_id,
           CAST(TRIM(SUBSTRING_INDEX(cuisines, ',', 1)) AS CHAR(255)),
           CAST(CASE WHEN LOCATE(',', cuisines) > 0
                     THEN SUBSTRING(cuisines, LOCATE(',', cuisines) + 1)
                     ELSE NULL END AS CHAR(1000))
    FROM restaurant_listings
    WHERE cuisines IS NOT NULL AND TRIM(cuisines) <> ''
    UNION ALL
    SELECT listing_id,
           CAST(TRIM(SUBSTRING_INDEX(remaining, ',', 1)) AS CHAR(255)),
           CAST(CASE WHEN LOCATE(',', remaining) > 0
                     THEN SUBSTRING(remaining, LOCATE(',', remaining) + 1)
                     ELSE NULL END AS CHAR(1000))
    FROM cuisine_split
    WHERE remaining IS NOT NULL AND TRIM(remaining) <> ''
)
SELECT cuisine_label,
       COUNT(DISTINCT listing_id) AS listings_with_cuisine
FROM cuisine_split
WHERE cuisine_label <> ''
GROUP BY cuisine_label
ORDER BY listings_with_cuisine DESC, cuisine_label
LIMIT 20;
```

**Actual result:** Not executed in MySQL in this environment; no SQL result is claimed.

**Business interpretation:** Identify cuisine labels that occur most often. Since listings can carry several cuisines, the totals overlap and should not be summed as unique restaurants.

### Q09. Average approximate cost for two by location.

**SQL file:** `sql/02_data_analysis.sql`

**Explanation:** Why: AVG ignores missing costs; the count shows how many observations support it.

**SQL query used:**

```sql
SELECT location,
       COUNT(approx_cost_for_two_people) AS listings_with_cost,
       ROUND(AVG(approx_cost_for_two_people), 2) AS average_cost_for_two
FROM restaurant_listings
WHERE location IS NOT NULL
GROUP BY location
ORDER BY average_cost_for_two DESC, listings_with_cost DESC;
```

**Actual result:** Not executed in MySQL in this environment; no SQL result is claimed.

**Business interpretation:** Compare typical listed two-person costs between locations; the count reveals how much evidence supports each average.

### Q10. Top 10 highest-rated listings with a minimum of 100 votes.

**SQL file:** `sql/02_data_analysis.sql`

**Explanation:** Why: The vote threshold reduces rankings driven by very little feedback. Ties are ordered by votes, then name; it is still a top-ten row limit.

**SQL query used:**

```sql
SELECT listing_id, name, location, rate, votes, cuisines
FROM restaurant_listings
WHERE rate IS NOT NULL AND votes >= 100
ORDER BY rate DESC, votes DESC, name
LIMIT 10;
```

**Actual result:** Not executed in MySQL in this environment; no SQL result is claimed.

**Business interpretation:** Find high-rated listings with at least 100 votes, reducing the chance that a tiny feedback sample dominates the top ten.

### Q11. Compare online-order availability.

**SQL file:** `sql/02_data_analysis.sql`

**Explanation:** Why: The Yes percentage uses only known Yes/No flags; missing flags are shown separately instead of being silently counted as No.

**SQL query used:**

```sql
SELECT COUNT(*) AS total_listings,
       SUM(online_order = 'Yes') AS yes_listings,
       SUM(online_order = 'No') AS no_listings,
       SUM(online_order IS NULL) AS missing_flag_listings,
       ROUND(100.0 * SUM(online_order = 'Yes') /
             NULLIF(SUM(online_order IN ('Yes', 'No')), 0), 2) AS yes_percent_of_known
FROM restaurant_listings;
```

**Actual result:** Not executed in MySQL in this environment; no SQL result is claimed.

**Business interpretation:** Measure online-order adoption among listings with known Yes/No values while keeping missing flags visible.

### Q12. Compare table-booking availability.

**SQL file:** `sql/02_data_analysis.sql`

**Explanation:** Why: Unknown flags are reported separately and excluded from the known-value percentage denominator.

**SQL query used:**

```sql
SELECT COUNT(*) AS total_listings,
       SUM(book_table = 'Yes') AS yes_listings,
       SUM(book_table = 'No') AS no_listings,
       SUM(book_table IS NULL) AS missing_flag_listings,
       ROUND(100.0 * SUM(book_table = 'Yes') /
             NULLIF(SUM(book_table IN ('Yes', 'No')), 0), 2) AS yes_percent_of_known
FROM restaurant_listings;
```

**Actual result:** Not executed in MySQL in this environment; no SQL result is claimed.

**Business interpretation:** Measure table-booking adoption among known flags without treating missing values as No.

### Q13. Restaurant-type labels with the highest average ratings.

**SQL file:** `sql/02_data_analysis.sql`

**Explanation:** Why: rest_type can contain multiple comma-separated labels. Listings count under each type label. Requiring 100 rated listings makes the comparison less sensitive to tiny samples; AVG excludes NULL ratings.

**SQL query used:**

```sql
WITH RECURSIVE type_split (listing_id, type_label, remaining) AS (
    SELECT listing_id,
           CAST(TRIM(SUBSTRING_INDEX(rest_type, ',', 1)) AS CHAR(255)),
           CAST(CASE WHEN LOCATE(',', rest_type) > 0
                     THEN SUBSTRING(rest_type, LOCATE(',', rest_type) + 1)
                     ELSE NULL END AS CHAR(1000))
    FROM restaurant_listings
    WHERE rest_type IS NOT NULL AND TRIM(rest_type) <> ''
    UNION ALL
    SELECT listing_id,
           CAST(TRIM(SUBSTRING_INDEX(remaining, ',', 1)) AS CHAR(255)),
           CAST(CASE WHEN LOCATE(',', remaining) > 0
                     THEN SUBSTRING(remaining, LOCATE(',', remaining) + 1)
                     ELSE NULL END AS CHAR(1000))
    FROM type_split
    WHERE remaining IS NOT NULL AND TRIM(remaining) <> ''
),
type_pairs AS (
    SELECT DISTINCT listing_id, type_label
    FROM type_split
    WHERE type_label <> ''
),
type_ratings AS (
    SELECT t.type_label,
           COUNT(DISTINCT CASE WHEN r.rate IS NOT NULL THEN r.listing_id END) AS rated_listings,
           AVG(r.rate) AS average_rating
    FROM type_pairs AS t
    JOIN restaurant_listings AS r ON r.listing_id = t.listing_id
    GROUP BY t.type_label
)
SELECT type_label, rated_listings, ROUND(average_rating, 2) AS average_rating
FROM type_ratings
WHERE rated_listings >= 100
ORDER BY average_rating DESC, rated_listings DESC;
```

**Actual result:** Not executed in MySQL in this environment; no SQL result is claimed.

**Business interpretation:** Compare ratings for individual restaurant-type labels. Multi-type listings appear in each relevant group; the minimum sample rule supports fairer comparisons.

### Q14. Total votes by location.

**SQL file:** `sql/02_data_analysis.sql`

**Explanation:** Why: SUM ignores NULL votes; a missing location is not grouped as an area.

**SQL query used:**

```sql
SELECT location,
       SUM(votes) AS total_votes,
       COUNT(votes) AS listings_with_vote_count
FROM restaurant_listings
WHERE location IS NOT NULL
GROUP BY location
ORDER BY total_votes DESC, location;
```

**Actual result:** Not executed in MySQL in this environment; no SQL result is claimed.

**Business interpretation:** Use total votes as a rough engagement or visibility signal for each location; large totals can also reflect more listings.

### Q15. Expensive restaurant categories by platform listing type.

**SQL file:** `sql/02_data_analysis.sql`

**Explanation:** Why: listed_in_type is one category field per row, unlike multi-label rest_type. The 100-cost-observation minimum avoids emphasizing very small categories.

**SQL query used:**

```sql
SELECT listed_in_type,
       COUNT(approx_cost_for_two_people) AS listings_with_cost,
       ROUND(AVG(approx_cost_for_two_people), 2) AS average_cost_for_two,
       MAX(approx_cost_for_two_people) AS highest_cost_for_two
FROM restaurant_listings
WHERE listed_in_type IS NOT NULL
GROUP BY listed_in_type
HAVING COUNT(approx_cost_for_two_people) >= 100
ORDER BY average_cost_for_two DESC;
```

**Actual result:** Not executed in MySQL in this environment; no SQL result is claimed.

**Business interpretation:** Compare the dataset?s single `listed_in_type` categories on approximate cost. The minimum count prevents very small groups from dominating.

### Q16. Use GROUP BY and HAVING to find locations with a meaningful rating sample.

**SQL file:** `sql/03_advanced_analysis.sql`

**Explanation:** Why: HAVING filters groups after aggregation. Only locations with at least 100 numeric ratings are included; NULL ratings do not count toward the threshold.

**SQL query used:**

```sql
SELECT location,
       COUNT(*) AS total_listings,
       COUNT(rate) AS rated_listings,
       ROUND(AVG(rate), 2) AS average_rating
FROM restaurant_listings
WHERE location IS NOT NULL
GROUP BY location
HAVING COUNT(rate) >= 100
ORDER BY average_rating DESC, rated_listings DESC;
```

**Actual result:** Not executed in MySQL in this environment; no SQL result is claimed.

**Business interpretation:** Rank locations only after requiring at least 100 rated listings, making the average-rating comparison less sensitive to small samples.

### Q17. Use CTEs to create a location performance view.

**SQL file:** `sql/03_advanced_analysis.sql`

**Explanation:** Why: The first CTE calculates comparable location measures; the outer query filters to locations with at least 100 ratings. Missing measure values are naturally excluded by AVG and SUM.

**SQL query used:**

```sql
WITH location_metrics AS (
    SELECT location,
           COUNT(*) AS listing_count,
           COUNT(rate) AS rated_listing_count,
           ROUND(AVG(rate), 3) AS average_rating,
           SUM(votes) AS total_votes,
           ROUND(AVG(approx_cost_for_two_people), 2) AS average_cost_for_two
    FROM restaurant_listings
    WHERE location IS NOT NULL
    GROUP BY location
)
SELECT location, listing_count, rated_listing_count, average_rating,
       total_votes, average_cost_for_two
FROM location_metrics
WHERE rated_listing_count >= 100
ORDER BY average_rating DESC, total_votes DESC;
```

**Actual result:** Not executed in MySQL in this environment; no SQL result is claimed.

**Business interpretation:** Combine listing volume, average rating, total votes, and cost into a location performance summary for planning.

### Q18. Use ROW_NUMBER() to rank listings inside each location.

**SQL file:** `sql/03_advanced_analysis.sql`

**Explanation:** Why: This returns up to three highly rated listings per location. The minimum vote threshold and tie-breakers make the ordering more useful.

**SQL query used:**

```sql
WITH ranked_listings AS (
    SELECT listing_id, name, location, rate, votes, cuisines,
           ROW_NUMBER() OVER (
               PARTITION BY location
               ORDER BY rate DESC, votes DESC, name ASC, listing_id ASC
           ) AS location_row_number
    FROM restaurant_listings
    WHERE location IS NOT NULL
      AND rate IS NOT NULL
      AND votes >= 100
)
SELECT listing_id, name, location, rate, votes, cuisines, location_row_number
FROM ranked_listings
WHERE location_row_number <= 3
ORDER BY location, location_row_number;
```

**Actual result:** Not executed in MySQL in this environment; no SQL result is claimed.

**Business interpretation:** Identify up to three highly rated, sufficiently voted listings within each neighborhood for local benchmarking.

### Q19. Use RANK() to rank popular cuisine labels.

**SQL file:** `sql/03_advanced_analysis.sql`

**Explanation:** Why: Recursive splitting counts each cuisine label separately. A listing with multiple labels is counted for each; DISTINCT prevents duplicate label text within one listing from inflating the count. Ties share the same rank.

**SQL query used:**

```sql
WITH RECURSIVE cuisine_split (listing_id, cuisine_label, remaining) AS (
    SELECT listing_id,
           CAST(TRIM(SUBSTRING_INDEX(cuisines, ',', 1)) AS CHAR(255)),
           CAST(CASE WHEN LOCATE(',', cuisines) > 0
                     THEN SUBSTRING(cuisines, LOCATE(',', cuisines) + 1)
                     ELSE NULL END AS CHAR(1000))
    FROM restaurant_listings
    WHERE cuisines IS NOT NULL AND TRIM(cuisines) <> ''
    UNION ALL
    SELECT listing_id,
           CAST(TRIM(SUBSTRING_INDEX(remaining, ',', 1)) AS CHAR(255)),
           CAST(CASE WHEN LOCATE(',', remaining) > 0
                     THEN SUBSTRING(remaining, LOCATE(',', remaining) + 1)
                     ELSE NULL END AS CHAR(1000))
    FROM cuisine_split
    WHERE remaining IS NOT NULL AND TRIM(remaining) <> ''
),
cuisine_counts AS (
    SELECT cuisine_label, COUNT(DISTINCT listing_id) AS listing_count
    FROM cuisine_split
    WHERE cuisine_label <> ''
    GROUP BY cuisine_label
)
SELECT cuisine_label, listing_count,
       RANK() OVER (ORDER BY listing_count DESC) AS popularity_rank
FROM cuisine_counts
ORDER BY popularity_rank, cuisine_label
LIMIT 25;
```

**Actual result:** Not executed in MySQL in this environment; no SQL result is claimed.

**Business interpretation:** Rank cuisine labels while allowing tied cuisine counts to share a rank. Counts overlap across multi-cuisine listings.

### Q20. Use CASE WHEN to categorize listings by approximate cost for two.

**SQL file:** `sql/03_advanced_analysis.sql`

**Explanation:** Why: The ranges are transparent business groupings. Missing costs stay in an explicit Unknown band rather than being assigned to a price category.

**SQL query used:**

```sql
SELECT CASE
           WHEN approx_cost_for_two_people IS NULL THEN 'Unknown'
           WHEN approx_cost_for_two_people <= 300 THEN 'Budget (<= 300)'
           WHEN approx_cost_for_two_people <= 700 THEN 'Mid-range (301-700)'
           WHEN approx_cost_for_two_people <= 1500 THEN 'Premium (701-1500)'
           ELSE 'Luxury (> 1500)'
       END AS price_band,
       COUNT(*) AS listing_count,
       COUNT(rate) AS rated_listing_count,
       ROUND(AVG(rate), 2) AS average_rating,
       ROUND(AVG(votes), 1) AS average_votes
FROM restaurant_listings
GROUP BY price_band
ORDER BY CASE price_band
             WHEN 'Budget (<= 300)' THEN 1
             WHEN 'Mid-range (301-700)' THEN 2
             WHEN 'Premium (701-1500)' THEN 3
             WHEN 'Luxury (> 1500)' THEN 4
             ELSE 5
         END;
```

**Actual result:** Not executed in MySQL in this environment; no SQL result is claimed.

**Business interpretation:** Segment listings into transparent approximate price bands, including an explicit Unknown group for missing cost.

### Q21. Compare each listing's rating with its location's average.

**SQL file:** `sql/03_advanced_analysis.sql`

**Explanation:** Why: Window averages preserve individual listing rows while adding a location baseline. Rows with missing ratings have a NULL difference.

**SQL query used:**

```sql
WITH location_comparison AS (
    SELECT listing_id, name, location, rate, votes,
           AVG(rate) OVER (PARTITION BY location) AS location_average_rating,
           COUNT(rate) OVER (PARTITION BY location) AS location_rated_listing_count
    FROM restaurant_listings
    WHERE location IS NOT NULL
)
SELECT listing_id, name, location, rate, votes,
       ROUND(location_average_rating, 2) AS location_average_rating,
       ROUND(rate - location_average_rating, 2) AS difference_from_location_average,
       location_rated_listing_count
FROM location_comparison
WHERE rate IS NOT NULL
ORDER BY difference_from_location_average DESC, votes DESC
LIMIT 100;
```

**Actual result:** Not executed in MySQL in this environment; no SQL result is claimed.

**Business interpretation:** Show whether each rated listing is above or below its own location?s average; this provides a local benchmark rather than comparing different areas directly.

### Q22. Analyze the relationship between ratings and votes.

**SQL file:** `sql/03_advanced_analysis.sql`

**Explanation:** Why: The formula calculates Pearson correlation from aggregates for rows where both fields exist. It measures association, not causation. A zero standard deviation would make the correlation undefined (NULL).

**SQL query used:**

```sql
SELECT COUNT(*) AS listings_with_rating_and_votes,
       ROUND(AVG(rate), 3) AS average_rating,
       ROUND(AVG(votes), 1) AS average_votes,
       ROUND(
           (AVG(rate * votes) - AVG(rate) * AVG(votes)) /
           NULLIF(STDDEV_POP(rate) * STDDEV_POP(votes), 0),
           3
       ) AS pearson_rating_vote_correlation
FROM restaurant_listings
WHERE rate IS NOT NULL AND votes IS NOT NULL;
```

**Actual result:** Not executed in MySQL in this environment; no SQL result is claimed.

**Business interpretation:** Estimate the linear association between votes and ratings among listings with both fields. Correlation does not prove that votes cause ratings to change.

## Python EDA cross-checks

These are actual results calculated in Phase 3 from `data/zomato_cleaned.csv` with Pandas. They are useful targets for checking equivalent SQL after import, but they are **Python results, not MySQL query outputs**. Use listing rows as the grain, count known values only for percentages, and split comma-separated labels for cuisine/type counts.

| Matching SQL topics | Python-calculated cross-check |
|---|---|
| Q06 locations by listing count | BTM: 5,124 listings; the top ten locations account for 45.1% of listings with a known location. |
| Q07 / Q16 / Q17 location ratings (100+ rated listings) | Lavelle Road: mean rating 4.14/5 across 487 rated listings. |
| Q08 / Q19 cuisine labels | North Indian is most frequent, appearing in 21,085 listings. Cuisine totals overlap because one listing can name several cuisines. |
| Q11 online-order comparison | 58.9% of listings with a known Yes/No flag are marked Yes. |
| Q12 table-booking comparison | 12.5% of listings with a known Yes/No flag are marked Yes. |
| Q14 location vote totals | Koramangala 5th Block has 2,219,506 total votes. |
| Q22 rating/vote association | Pearson correlation: 0.434 across 41,665 listings with both numeric ratings and votes. |
| Import-level checks | 51,717 rows, 93 distinct known locations, and 10,052 missing numeric ratings. |

The import-level and EDA figures should match when equivalent filters and denominators are used. Q10 has a 100-vote threshold and was not ranked in the EDA summary, so no top-ten result is asserted for it. Cost quartiles and Q20 price bands also differ: quartiles are data-derived while Q20 uses fixed cutoffs.

## Files and next action

Run `sql/01_database_setup.sql`, import the CSV as described in `sql/README.md`, and then run `sql/02_data_analysis.sql` and `sql/03_advanced_analysis.sql` in MySQL Workbench. No Power BI or Streamlit work was started.
