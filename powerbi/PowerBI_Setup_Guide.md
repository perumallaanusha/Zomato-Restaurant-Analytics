# Power BI Desktop Setup Guide

This guide prepares the model and walks through the report in Power BI Desktop. The CSV is read-only: transformations are saved in the Power BI model, not written back to `data/zomato_cleaned.csv`.

## Current project files and data

The cleaned file is `data/zomato_cleaned.csv` (574,044,587 bytes, about 547 MiB), with **51,717 rows and 17 columns**:

`url`, `address`, `name`, `online_order`, `book_table`, `rate`, `votes`, `phone`, `location`, `rest_type`, `dish_liked`, `cuisines`, `approx_cost_for_two_people`, `reviews_list`, `menu_item`, `listed_in_type`, `listed_in_city`.

Pandas read the cleaned measures as `rate=float64`, `votes=int64`, and `approx_cost_for_two_people=float64`; the other columns are text-like. The CSV does not include a unique restaurant ID. The report model creates a Power Query `ListingID` index solely to identify each imported listing row. It is not a source business ID and does not prove that rows represent separate businesses.

The report uses nine source fields: `name`, `online_order`, `book_table`, `rate`, `votes`, `location`, `rest_type`, `cuisines`, and `approx_cost_for_two_people`. It does not need the very large `reviews_list` or `menu_item` values, or the unused `url`, `address`, `phone`, `dish_liked`, `listed_in_type`, and `listed_in_city` fields. Excluding those fields from the Power BI model reduces its size; the source CSV still keeps all 17 columns.

## 1. Import with Power Query

1. Open Power BI Desktop and choose **Home → Get data → Text/CSV**.
2. Select `data/zomato_cleaned.csv` and verify the preview shows a comma-delimited table with the expected header names.
3. Choose **Transform Data** rather than loading immediately. In Power Query Editor, rename the query to `Restaurants`.
4. Add the row key before filtering, sorting, or splitting any columns: choose **Add Column → Index Column → From 1**; rename it `ListingID` and set the type to **Whole Number**. It is a model-only row key.
5. Select **Home → Choose Columns** and keep only:

   - `ListingID`
   - `name`
   - `online_order`
   - `book_table`
   - `rate`
   - `votes`
   - `location`
   - `rest_type`
   - `cuisines`
   - `approx_cost_for_two_people`

6. Rename those fields for readable DAX and visual field wells:

   | CSV column | Model column |
   |---|---|
   | `name` | `RestaurantName` |
   | `online_order` | `OnlineOrder` |
   | `book_table` | `BookTable` |
   | `rate` | `Rating` |
   | `votes` | `Votes` |
   | `location` | `Location` |
   | `rest_type` | `RestaurantType` |
   | `cuisines` | `Cuisines` |
   | `approx_cost_for_two_people` | `ApproxCostForTwo` |

7. Set data types explicitly in Power Query:

   | Field | Power Query type | Check |
   |---|---|---|
   | `ListingID` | Whole Number | Unique for every imported row; no source ID is implied. |
   | `RestaurantName`, `OnlineOrder`, `BookTable`, `Location`, `RestaurantType`, `Cuisines` | Text | Blanks should display as `null`; trim category text if any whitespace remains. |
   | `Rating` | Decimal Number | Numeric values should be from 0 to 5; blank remains null. |
   | `Votes` | Whole Number | Counts should be nonnegative; blank remains null if one is encountered. |
   | `ApproxCostForTwo` | Decimal Number | Numeric and nonnegative; blank remains null. |

8. Inspect the query for type-conversion errors before choosing **Close & Apply**. If a conversion error occurs, inspect its source value first. Replace a genuinely invalid value with `null`; do not replace missing ratings, costs, or votes with zero, and do not delete those listings.
9. Do not use Remove Duplicates on restaurant names, addresses, locations, or URLs. Repeated-looking rows may be branches or separate listings; this project uses the source row as its analysis grain.

The Text/CSV connector opens a preview and provides **Transform Data** in Power Query Desktop; Microsoft documents this flow in the [Power Query Text/CSV connector guide](https://learn.microsoft.com/power-query/connectors/text-csv).

## 2. Make a cuisine bridge for correct slicer behavior

A comma-separated cuisine field can contain multiple values. Do not split cuisines into the main `Restaurants` table: that would duplicate listing rows and inflate totals, votes, and averages.

1. In Power Query, right-click `Restaurants` and select **Reference**. Rename the new query `RestaurantCuisineBridge`.
2. Keep only `ListingID` and `Cuisines`.
3. Select `Cuisines`, then choose **Split Column → By Delimiter**. Set delimiter to comma, open **Advanced options**, and choose **Split into Rows**.
4. Rename `Cuisines` to `Cuisine`. Apply **Transform → Format → Trim**.
5. Filter out null and empty cuisine labels.
6. Select both `ListingID` and `Cuisine`, then choose **Remove Rows → Remove Duplicates**. This ensures one listing appears at most once under a given cuisine label.
7. Right-click `RestaurantCuisineBridge`, select **Reference**, keep only `Cuisine`, remove duplicates, and rename the query `DimCuisine`.
8. Confirm `DimCuisine[Cuisine]` has unique nonblank labels. Keep `Restaurants` at one row per CSV row.

## 3. Create model relationships

Choose **Model view** and create these active relationships:

| From | To | Cardinality | Cross-filter direction |
|---|---|---|---|
| `Restaurants[ListingID]` | `RestaurantCuisineBridge[ListingID]` | One-to-many (1:*) | Both |
| `DimCuisine[Cuisine]` | `RestaurantCuisineBridge[Cuisine]` | One-to-many (1:*) | Single, from `DimCuisine` to the bridge |

The first relationship must filter both ways so a selected cuisine can filter the one-row-per-listing `Restaurants` fact table through the bridge. This model has one bridge path; avoid adding other bidirectional bridges unless you review the resulting filter paths. Bidirectional filtering can create ambiguous paths or performance costs, so use it only for this required path; see Microsoft's [relationship guidance](https://learn.microsoft.com/en-us/power-bi/transform-model/desktop-relationships-understand).

If Desktop reports an ambiguous relationship, stop and review the model rather than forcing extra bidirectional relationships. Do not create a direct `Restaurants[Cuisines]` relationship; it is multi-valued text.

## 4. Add DAX fields and measures

Use `powerbi/DAX_Measures.md` to create the service-status, rating-band, cost-band, cost-bin, and vote-log calculated columns, then add the measures with **Modeling → New measure**. The measures are defined for the tables and relationships above. Create each calculated column in `Restaurants` unless the DAX guide says otherwise.

The calculated `OnlineOrderStatus` and `TableBookingStatus` columns display missing flags as `Unknown`, keeping them separate from `No`. Rating and cost slicers use numeric columns; by default, a Between slicer excludes blanks when a numeric range is selected. The DAX guide explains how to interpret that selection.

## 5. Apply the project theme

1. Choose **View → Themes → Browse for themes**.
2. Select `powerbi/zomato_theme.json`.
3. Use a warm off-white canvas, charcoal headings, terracotta highlights, and green secondary indicators. Keep alert colors consistent and avoid using red and green as the only way to distinguish categories.

Microsoft documents JSON theme import in [Use report themes in Power BI](https://learn.microsoft.com/en-us/power-bi/desktop-report-themes).

## 6. Create the five report pages

Follow the exact visual and field assignments in `powerbi/Dashboard_Design.md`:

1. Rename the first page **Restaurant Overview**.
2. Add pages **Location Analysis**, **Cuisine Analysis**, **Customer and Price**, and **Ordering and Booking**.
3. Add the six slicers on the first page: Location, Cuisine, Rating, ApproxCostForTwo, OnlineOrderStatus, and TableBookingStatus.
4. With each slicer selected, open **View → Sync slicers**. Check **Sync** for all five pages. Check **Visible** on all pages if you want a consistent slicer rail everywhere; otherwise keep it visible on the overview and sync it invisibly on the other pages.
5. Add each visual from the design guide and assign the specified fields and measures.
6. Use **Format → Edit interactions** to confirm slicers filter every relevant visual. Keep the cuisine slicer linked through the model relationships and confirm that KPI listing counts do not jump to the number of cuisine labels.
7. For Top 10 visuals, use the visual-level filter on the category field: change filter type to **Top N**, enter `10`, add the appropriate count measure to **By value**, then select **Apply filter**. Sort the visual descending by the same measure.
8. Format rating measures to 2 decimals, percentages to 1 decimal place, and counts with thousands separators. Add sample sizes to tooltips for rating comparisons.
9. Check every page at report-canvas size and use **View → Page view → Fit to page** to review the layout.

Microsoft's [slicer guide](https://learn.microsoft.com/en-us/power-bi/visuals/power-bi-visualization-slicers) describes syncing slicers through the Sync slicers pane. The interface labels can vary slightly between Desktop releases.

## 7. Validate the Power BI model

Use these expected values as checks when the report has no slicers selected. They were calculated from the cleaned CSV with Pandas and the same listing-row grain; they are **not Power BI Desktop test results**.

| Check | Expected from cleaned CSV / Python EDA |
|---|---:|
| Fact rows / total listings | 51,717 |
| Numeric rated listings | 41,665 |
| Missing numeric ratings | 10,052 |
| Average rating | 3.7004 (about 3.70) |
| Average approximate cost for two | 555.4316 (about 555) |
| Total votes | 14,671,985 |
| Online-order Yes share among known Yes/No flags | 58.9% |
| Table-booking Yes share among known Yes/No flags | 12.5% |
| Top location by listing rows | BTM: 5,124 |
| North Indian listings in cuisine bridge | 21,085 |

Check location and cuisine filtering separately. Selecting North Indian should yield 21,085 distinct listings for that label, not a sum of all cuisine-label counts. The total listing measure should equal `COUNTROWS(Restaurants)` under the active report context.

Differences are expected after slicers: numeric rating/cost averages use only nonblank values, numeric Between slicers exclude blanks, unknown service flags are not in the known Yes/No percentage denominator, and cuisine totals overlap because a listing can have more than one cuisine.

## 8. Save the PBIX

1. In Desktop, choose **File → Save As**.
2. Save the report as `powerbi/Zomato_Restaurant_Analytics.pbix` inside the project folder.
3. Reopen the saved PBIX once, confirm refresh succeeds, check all five pages, and save again.
4. Keep the CSV in its current `data` path or update the data source path through **Transform data → Data source settings** if the project folder moves.

No `.pbix` file has been created or verified by this project preparation. The actual report, model, visuals, and final save must be completed in Power BI Desktop.

## Official references

- [Import text and CSV files with Power Query](https://learn.microsoft.com/power-query/connectors/text-csv)
- [Understand model relationships](https://learn.microsoft.com/en-us/power-bi/transform-model/desktop-relationships-understand)
- [Use report themes](https://learn.microsoft.com/en-us/power-bi/desktop-report-themes)
- [Sync slicers across report pages](https://learn.microsoft.com/en-us/power-bi/visuals/power-bi-visualization-slicers)
