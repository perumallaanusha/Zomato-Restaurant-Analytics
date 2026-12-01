-- Zomato Restaurant Analytics: basic and intermediate analysis
-- MySQL 8.0. Run sql/01_database_setup.sql, then import data first.
USE zomato_analytics;

-- BASIC QUERIES

-- Q01: Display all restaurant listings.
-- Why: Shows every imported listing and its columns. This can return 51,000+
-- rows with large review/menu text; use LIMIT while exploring in Workbench.
SELECT *
FROM restaurant_listings
ORDER BY listing_id;

-- Q02: Find listings in a selected location.
-- Why: Replace 'BTM' with the location you want to inspect.
SELECT listing_id, name, location, rate, votes, cuisines,
       approx_cost_for_two_people, online_order, book_table
FROM restaurant_listings
WHERE location = 'BTM'
ORDER BY rate DESC, votes DESC;

-- Q03: Find restaurants with ratings above 4.
-- Why: NULL ratings are naturally excluded by the comparison.
SELECT listing_id, name, location, rate, votes
FROM restaurant_listings
WHERE rate > 4.0
ORDER BY rate DESC, votes DESC;

-- Q04: Find listings accepting online orders.
-- Why: Filtering for Yes excludes NULL and any unknown flag values.
SELECT listing_id, name, location, rate, online_order
FROM restaurant_listings
WHERE online_order = 'Yes'
ORDER BY location, name;

-- Q05: Find listings offering table booking.
-- Why: Filtering for Yes excludes unavailable flags.
SELECT listing_id, name, location, rate, book_table
FROM restaurant_listings
WHERE book_table = 'Yes'
ORDER BY location, name;

-- INTERMEDIATE QUERIES

-- Q06: Top 10 locations by listing count.
-- Why: Missing locations are excluded because they cannot be assigned to an area.
SELECT location, COUNT(*) AS listing_count
FROM restaurant_listings
WHERE location IS NOT NULL
GROUP BY location
ORDER BY listing_count DESC, location
LIMIT 10;

-- Q07: Average rating for each location.
-- Why: AVG ignores NULL ratings; rated_listing_count makes the sample size visible.
SELECT location,
       COUNT(rate) AS rated_listing_count,
       ROUND(AVG(rate), 2) AS average_rating
FROM restaurant_listings
WHERE location IS NOT NULL
GROUP BY location
ORDER BY average_rating DESC, rated_listing_count DESC;

-- Q08: Most popular cuisine labels, splitting comma-separated cuisines.
-- Why: A listing can have multiple cuisines, so it contributes once to each
-- label. COUNT(DISTINCT listing_id) avoids double-counting a repeated label
-- within one listing. The source cuisine labels do not contain embedded commas.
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

-- Q09: Average approximate cost for two by location.
-- Why: AVG ignores missing costs; the count shows how many observations support it.
SELECT location,
       COUNT(approx_cost_for_two_people) AS listings_with_cost,
       ROUND(AVG(approx_cost_for_two_people), 2) AS average_cost_for_two
FROM restaurant_listings
WHERE location IS NOT NULL
GROUP BY location
ORDER BY average_cost_for_two DESC, listings_with_cost DESC;

-- Q10: Top 10 highest-rated listings with a minimum of 100 votes.
-- Why: The vote threshold reduces rankings driven by very little feedback.
-- Ties are ordered by votes, then name; it is still a top-ten row limit.
SELECT listing_id, name, location, rate, votes, cuisines
FROM restaurant_listings
WHERE rate IS NOT NULL AND votes >= 100
ORDER BY rate DESC, votes DESC, name
LIMIT 10;

-- Q11: Compare online-order availability.
-- Why: The Yes percentage uses only known Yes/No flags; missing flags are
-- shown separately instead of being silently counted as No.
SELECT COUNT(*) AS total_listings,
       SUM(online_order = 'Yes') AS yes_listings,
       SUM(online_order = 'No') AS no_listings,
       SUM(online_order IS NULL) AS missing_flag_listings,
       ROUND(100.0 * SUM(online_order = 'Yes') /
             NULLIF(SUM(online_order IN ('Yes', 'No')), 0), 2) AS yes_percent_of_known
FROM restaurant_listings;

-- Q12: Compare table-booking availability.
-- Why: Unknown flags are reported separately and excluded from the known-value
-- percentage denominator.
SELECT COUNT(*) AS total_listings,
       SUM(book_table = 'Yes') AS yes_listings,
       SUM(book_table = 'No') AS no_listings,
       SUM(book_table IS NULL) AS missing_flag_listings,
       ROUND(100.0 * SUM(book_table = 'Yes') /
             NULLIF(SUM(book_table IN ('Yes', 'No')), 0), 2) AS yes_percent_of_known
FROM restaurant_listings;

-- Q13: Restaurant-type labels with the highest average ratings.
-- Why: rest_type can contain multiple comma-separated labels. Listings count
-- under each type label. Requiring 100 rated listings makes the comparison
-- less sensitive to tiny samples; AVG excludes NULL ratings.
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

-- Q14: Total votes by location.
-- Why: SUM ignores NULL votes; a missing location is not grouped as an area.
SELECT location,
       SUM(votes) AS total_votes,
       COUNT(votes) AS listings_with_vote_count
FROM restaurant_listings
WHERE location IS NOT NULL
GROUP BY location
ORDER BY total_votes DESC, location;

-- Q15: Expensive restaurant categories by platform listing type.
-- Why: listed_in_type is one category field per row, unlike multi-label rest_type.
-- The 100-cost-observation minimum avoids emphasizing very small categories.
SELECT listed_in_type,
       COUNT(approx_cost_for_two_people) AS listings_with_cost,
       ROUND(AVG(approx_cost_for_two_people), 2) AS average_cost_for_two,
       MAX(approx_cost_for_two_people) AS highest_cost_for_two
FROM restaurant_listings
WHERE listed_in_type IS NOT NULL
GROUP BY listed_in_type
HAVING COUNT(approx_cost_for_two_people) >= 100
ORDER BY average_cost_for_two DESC;
