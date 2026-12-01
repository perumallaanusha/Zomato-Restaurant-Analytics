# Zomato Restaurant EDA: Findings and Business Insights

Analysis used `data/zomato_cleaned.csv`. The cleaned dataset was read with selected columns in 10,000-row chunks; the source and cleaned CSV files were not modified.

## Dataset scope and descriptive statistics

- Listings analyzed: **51,717**; selected columns: **11**.
- Known locations: **93**.
- Numeric ratings: **41,665** (80.6% of listings), mean **3.70**, median **3.70**.
- Votes: mean **283.7**, median **41**, 90th percentile **703**.
- Approximate cost for two: mean **INR 555**, median **INR 400**, 90th percentile **INR 1,100**.

## Business insights

1. The cleaned data contains **51,717 listings** across **93 known locations**; 51,696 rows have a location value.
2. **BTM** has the most listings (**5,124**), equal to **9.9%** of listings with known locations.
3. The top ten locations together account for **45.1%** of listings with known locations, showing how concentrated this dataset is in its largest areas.
4. The most frequent cuisine label is **North Indian**, appearing in **21,085** listings. Cuisine totals can exceed listings because many restaurants list several cuisines.
5. The most frequent restaurant type label is **Quick Bites** (**20,639** listings include it). Multi-type listings are counted under each applicable label.
6. The average numeric rating is **3.70/5** and the median is **3.70/5**. Numeric ratings are available for **80.6%** of listings; unavailable ratings were excluded.
7. Among locations with at least 100 rated listings, **Lavelle Road** has the highest mean rating (**4.14/5**, n=487). The minimum-count rule avoids ranking locations on very small samples.
8. Approximate cost for two has a median of **INR 400** and a mean of **INR 555** across listings with a cost. The mean is more affected by high-cost listings than the median.
9. **58.9%** of listings with a recorded online-order flag are marked Yes.
10. **12.5%** of listings with a recorded table-booking flag are marked Yes.
11. Votes have a median of **41** and a mean of **283.7** per listing. The higher mean reflects a long upper tail of highly voted listings.
12. Votes and ratings have a Pearson correlation of **0.434** (Spearman **0.698**, n=41,665). This describes association only; it does not show that votes cause ratings to rise.
13. Average rating is **3.57/5** in the lowest cost quartile (n=12,587) versus **3.99/5** in the highest cost quartile (n=10,351). These are descriptive groups, not a causal price effect.
14. **Koramangala 5th Block** has the largest combined vote total (**2,219,506**), a useful engagement signal that should be read alongside its number of listings.

## Reading the charts responsibly

- Each row is treated as a listing, not necessarily one distinct business. Repeated listings/branches were not removed based on name or location.
- Missing ratings, costs, and flags are excluded from calculations that need those values; missing values were not imputed.
- Cuisine and type label counts can overlap because a listing may contain multiple labels.
- Location rating comparisons require at least 100 numeric ratings per location. The cost histogram displays values through the 99th percentile to keep the bulk of the distribution readable; descriptive statistics use all available costs.
- Vote-rating correlation and cost-rating comparisons are descriptive and do not establish causation.

## Generated visualizations

- `visualizations/01_restaurant_distribution_by_location.png`
- `visualizations/02_top_10_locations.png`
- `visualizations/03_popular_cuisines.png`
- `visualizations/04_restaurant_types.png`
- `visualizations/05_rating_distribution.png`
- `visualizations/06_average_rating_by_location.png`
- `visualizations/07_cost_distribution.png`
- `visualizations/08_online_order_availability.png`
- `visualizations/09_table_booking_availability.png`
- `visualizations/10_votes_distribution.png`
- `visualizations/11_votes_vs_ratings.png`
- `visualizations/12_cost_vs_ratings.png`
- `visualizations/13_location_performance.png`
- `visualizations/14_total_votes_by_location.png`
- `visualizations/15_online_order_by_location.png`
