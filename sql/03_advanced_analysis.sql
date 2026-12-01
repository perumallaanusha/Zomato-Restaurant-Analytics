-- Zomato Restaurant Analytics: advanced MySQL 8.0 analysis
-- This file uses CTEs and window functions available in MySQL 8.0.
USE zomato_analytics;

-- Q16: Use GROUP BY and HAVING to find locations with a meaningful rating sample.
-- Why: HAVING filters groups after aggregation. Only locations with at least
-- 100 numeric ratings are included; NULL ratings do not count toward the threshold.
SELECT location,
       COUNT(*) AS total_listings,
       COUNT(rate) AS rated_listings,
       ROUND(AVG(rate), 2) AS average_rating
FROM restaurant_listings
WHERE location IS NOT NULL
GROUP BY location
HAVING COUNT(rate) >= 100
ORDER BY average_rating DESC, rated_listings DESC;

-- Q17: Use CTEs to create a location performance view.
-- Why: The first CTE calculates comparable location measures; the outer query
-- filters to locations with at least 100 ratings. Missing measure values are
-- naturally excluded by AVG and SUM.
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

-- Q18: Use ROW_NUMBER() to rank listings inside each location.
-- Why: This returns up to three highly rated listings per location. The
-- minimum vote threshold and tie-breakers make the ordering more useful.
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

-- Q19: Use RANK() to rank popular cuisine labels.
-- Why: Recursive splitting counts each cuisine label separately. A listing
-- with multiple labels is counted for each; DISTINCT prevents duplicate label
-- text within one listing from inflating the count. Ties share the same rank.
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

-- Q20: Use CASE WHEN to categorize listings by approximate cost for two.
-- Why: The ranges are transparent business groupings. Missing costs stay in
-- an explicit Unknown band rather than being assigned to a price category.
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

-- Q21: Compare each listing's rating with its location's average.
-- Why: Window averages preserve individual listing rows while adding a
-- location baseline. Rows with missing ratings have a NULL difference.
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

-- Q22: Analyze the relationship between ratings and votes.
-- Why: The formula calculates Pearson correlation from aggregates for rows
-- where both fields exist. It measures association, not causation. A zero
-- standard deviation would make the correlation undefined (NULL).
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
