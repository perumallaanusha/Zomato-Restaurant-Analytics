# Power BI Dashboard Design Specification

This is a build specification for Power BI Desktop, not a generated report. Use the field names and measures exactly as defined in `PowerBI_Setup_Guide.md` and `DAX_Measures.md`.

## Shared canvas and visual style

- **Page size:** custom wide 16:9 canvas, recommended 1600 × 900 px. Use **View → Page view → Fit to page** to review the whole design.
- **Layout:** consistent 56–64 px header at the top; slim slicer rail on the left (about 220 px); chart/KPI area to the right; 20–24 px outer margins and consistent gutters.
- **Theme:** import `powerbi/zomato_theme.json`. Main ink `#25323A`, warm background `#F7F5F1`, terracotta `#C44D42`, green `#477B66`, gold `#D49A3A`, blue `#477A9E`.
- **Typography:** Segoe UI. Page title 24–30 pt, visual titles 12–16 pt, axes 10–12 pt. Use sentence case and descriptive units.
- **Number formatting:** listings and votes as whole numbers with separators; rating and cost averages to 2 decimals (or 0 for card readability); percentages to 1 decimal. Avoid 3D charts and unnecessary borders.
- **Currency:** `approx_cost_for_two_people` is numeric but has no currency-code column. If labeling visuals `INR`, state this is the project's Bengaluru dataset convention and verify it before presenting externally.
- **Missing data:** leave missing ratings/costs blank in averages. Use `Unknown` service-status calculated columns only for display. Never interpret blank as zero or as `No`.
- **Listing grain:** all counts and detail dots represent rows in the CSV. Do not deduplicate apparent branches. The cuisine bridge ensures a listing appears once per cuisine label and only once in overall listing counts.

## Slicer rail on all five pages

Create slicers from these fields and arrange them vertically in the left rail:

| Slicer | Field | Suggested style | Behavior |
|---|---|---|---|
| Location | `Restaurants[Location]` | Dropdown with search, multi-select | Blank location remains available as `(Blank)` if needed. |
| Cuisine | `DimCuisine[Cuisine]` | Dropdown with search, multi-select | Uses the cuisine bridge; a listing matches a selected cuisine label and remains one fact row. |
| Rating | `Restaurants[Rating]` | Between numeric slicer | Selecting a range excludes unrated rows; explain this in a small note or tooltip. |
| Approximate cost | `Restaurants[ApproxCostForTwo]` | Between numeric slicer | Selecting a range excludes rows with missing cost. |
| Online ordering | `Restaurants[OnlineOrderStatus]` | Dropdown | Values: Yes, No, Unknown. |
| Table booking | `Restaurants[TableBookingStatus]` | Dropdown | Values: Yes, No, Unknown. |

On Page 1, create all six slicers. In **View → Sync slicers**, sync every slicer across Pages 1–5. Choose whether the rail is visible on every page; keeping it visible makes the report easier to understand. A Between slicer is helpful for exploration but may use room; if necessary, show rating and cost as compact slicers with **Between** type and resize carefully.

After adding each slicer, use **Format → Edit interactions** and confirm it filters all relevant visuals. The online-order percentage and table-booking percentage KPI measures intentionally ignore their own status slicer to preserve a meaningful known-value adoption rate; the availability and rating visuals still respond to those slicers.

## Page 1 — Restaurant Overview

**Purpose:** give a recruiter an immediate snapshot of dataset scale, customer feedback, cost, and service adoption.

| Visual | Type | Field assignments | Filters / formatting |
|---|---|---|---|
| Total listings | Card | `Total Restaurant Listings` | Whole number; title “Restaurant Listings”. |
| Average rating | Card | `Average Restaurant Rating` | 2 decimals; title “Average Rating”. |
| Average cost | Card | `Average Approximate Cost for Two` | 0 decimals; title “Avg. Cost for Two”. Add the currency caveat if displaying INR. |
| Total votes | Card | `Total Votes` | Whole number with separators. |
| Online ordering | Card | `Online Ordering Percentage` | Percentage, 1 decimal. |
| Table booking | Card | `Table Booking Percentage` | Percentage, 1 decimal. |
| Top 10 locations | Clustered bar chart | Y-axis: `Restaurants[Location]`; X-axis: `Restaurant Count by Location`; tooltip: `Total Rated Restaurants`, `Average Restaurant Rating` | Visual filter: Location → **Top N** → 10 → **By value** `Restaurant Count by Location` → **Apply filter**. Sort descending. |
| Rating snapshot | Clustered column chart | X-axis: `Restaurants[Rating Band]`; Y-axis: `Total Restaurant Listings`; tooltip: `Total Rated Restaurants` | Sort by `Rating Band Sort`. “Unrated” is a separate category. |

Place six cards in one top row in the main canvas, then the two charts side by side below. If labels become crowded, use two rows of three cards.

## Page 2 — Location Analysis

**Purpose:** compare coverage, ratings, and approximate price by neighborhood.

| Visual | Type | Field assignments | Filters / formatting |
|---|---|---|---|
| Listings by location | Clustered bar chart | Y-axis: `Restaurants[Location]`; X-axis: `Restaurant Count by Location`; tooltip: `Total Rated Restaurants` | Top N 15 by listing count; descending. |
| Average rating by location | Clustered bar chart | Y-axis: `Restaurants[Location]`; X-axis: `Average Rating by Location`; tooltip: `Total Rated Restaurants` | Visual filter: `Total Rated Restaurants` ≥ 100; rating axis 0–5; sort descending. |
| Average cost by location | Clustered bar chart | Y-axis: `Restaurants[Location]`; X-axis: `Average Approximate Cost for Two`; tooltip: `Total Restaurant Listings` | Top 15 locations by listing count or apply a minimum of 30 cost observations. State which selection rule is used in the subtitle. |
| Location performance | Scatter chart | X-axis: `Average Rating by Location`; Y-axis: `Total Votes`; Size: `Restaurant Count by Location`; Details: `Restaurants[Location]`; tooltip: `Total Rated Restaurants`, `Average Approximate Cost for Two` | Visual filter: `Total Rated Restaurants` ≥ 100. Use moderate point transparency and informative tooltips. |

## Page 3 — Cuisine Analysis

**Purpose:** show cuisine demand without inflating restaurant totals.

| Visual | Type | Field assignments | Filters / formatting |
|---|---|---|---|
| Top 10 cuisines | Clustered bar chart | Y-axis: `DimCuisine[Cuisine]`; X-axis: `Cuisine Listing Count`; tooltip: `Average Rating by Cuisine`, `Total Rated Restaurants` | Top N 10 on Cuisine by `Cuisine Listing Count`; sort descending. |
| Cuisine-wise ratings | Clustered bar chart | Y-axis: `DimCuisine[Cuisine]`; X-axis: `Average Rating by Cuisine`; tooltip: `Cuisine Listing Count`, `Total Rated Restaurants` | Visual filter: `Total Rated Restaurants` ≥ 100; axis 0–5; sort descending. |
| Cuisine popularity comparison | Treemap | Group: `DimCuisine[Cuisine]`; Values: `Cuisine Listing Count`; tooltip: `Average Rating by Cuisine`, `Total Rated Restaurants` | Top 20 cuisines by count. Keep labels readable; use a bar chart instead if treemap labels are crowded. |

The cuisine dimension filters the cuisine bridge, which filters `Restaurants`. `Cuisine Listing Count` is a distinct count of `ListingID` in the bridge. Cuisine totals overlap across labels by design; the total-listings KPI remains a count of fact rows.

## Page 4 — Customer and Price Analysis

**Purpose:** explore rating shape, price spread, and the relationships between rating, votes, cost, and restaurant format.

| Visual | Type | Field assignments | Filters / formatting |
|---|---|---|---|
| Rating distribution | Clustered column chart | X-axis: `Restaurants[Rating Band]`; Y-axis: `Total Restaurant Listings` | Sort by `Rating Band Sort`; show Unrated separately. |
| Cost distribution | Clustered column chart | X-axis: `Restaurants[Cost Bin]`; Y-axis: `Total Restaurant Listings` | Visual filter: exclude `Cost Bin = Unknown`; sort by `Cost Bin Sort`. Label bins as cost intervals; confirm unit assumption before adding currency. |
| Cost versus rating | Scatter chart | X-axis: `Restaurants[ApproxCostForTwo]` (Average); Y-axis: `Average Restaurant Rating`; Details: `Restaurants[ListingID]`; tooltip: `RestaurantName`, `Location`, `Votes` | ListingID creates one point per listing. Keep a numeric axis; use filters to reduce clutter. Missing cost/rating rows do not plot. |
| Votes versus rating | Scatter chart | X-axis: `Restaurants[Votes Log10]`; Y-axis: `Restaurants[Rating]` (Average); Details: `Restaurants[ListingID]`; tooltip: `RestaurantName`, `Votes`, `Location` | Label X-axis “Log10(Votes + 1)” so zero-vote listings can appear. Use small markers and transparency. |
| Restaurant type comparison | Clustered bar chart | Y-axis: `Restaurants[RestaurantType]`; X-axis: `Average Restaurant Rating`; tooltip: `Total Restaurant Listings`, `Total Rated Restaurants` | Top 15 by listing count or require at least 100 rated listings. The source field can contain combined values such as “Cafe, Casual Dining”; this chart compares those recorded combinations as-is. |

Scatter charts with a point per listing can be dense. Use the report filters to focus on a region or price band, keep tooltips concise, and do not add a trendline unless you describe it as association rather than causation.

## Page 5 — Ordering and Booking

**Purpose:** compare service availability and ratings while keeping missing flags visible.

| Visual | Type | Field assignments | Filters / formatting |
|---|---|---|---|
| Online ordering availability | Donut chart | Legend: `Restaurants[OnlineOrderStatus]`; Values: `Online Order Listings by Status`; tooltip: `Online Order Share by Status` | Yes/No/Unknown colors: green/terracotta/gray. Show counts and percent of filtered listings. |
| Table booking availability | Donut chart | Legend: `Restaurants[TableBookingStatus]`; Values: `Table Booking Listings by Status`; tooltip: `Table Booking Share by Status` | Yes/No/Unknown colors: green/terracotta/gray. |
| Ratings by online ordering | Clustered column chart | X-axis: `Restaurants[OnlineOrderStatus]`; Y-axis: `Average Rating by Online Order Status`; tooltip: `Total Rated Restaurants`, `Total Restaurant Listings` | Axis 0–5; include Unknown where data exists. |
| Ratings by table booking | Clustered column chart | X-axis: `Restaurants[TableBookingStatus]`; Y-axis: `Average Rating by Table Booking Status`; tooltip: `Total Rated Restaurants`, `Total Restaurant Listings` | Axis 0–5; include Unknown where data exists. |
| Service comparison | Matrix | Rows: `Restaurants[OnlineOrderStatus]`; Columns: `Restaurants[TableBookingStatus]`; Values: `Total Restaurant Listings`, `Average Restaurant Rating` | Add sample count in the matrix; use conditional formatting sparingly. |

Do not interpret rating differences as a causal benefit of online ordering or table booking. Each group's rated-listing count should be visible in a tooltip or the matrix.

## Interaction and polish checklist

1. Sync all slicers across all five pages and test a location and a cuisine selection.
2. Test a rating and cost range; confirm that rows with missing values fall out of those numeric ranges. Clear the slicer to restore all rows.
3. Test OnlineOrderStatus = Unknown and TableBookingStatus = Unknown; confirm these are not grouped with No.
4. Select North Indian and confirm the listing KPI equals the distinct fact rows matching that label, not a sum across all cuisine labels.
5. Check the Top N filters after applying them; Power BI requires **Apply filter**.
6. Use **Edit interactions** to avoid one visual accidentally filtering a KPI when the intended behavior is highlight or no interaction.
7. Add alt text to visuals if the report will be shared; use descriptive titles and keep sample sizes in tooltips.
8. Save as `powerbi/Zomato_Restaurant_Analytics.pbix` only after the report has been built and verified in Desktop.

## Verification boundary

The specifications were checked against the CSV schema and Python EDA reference values. Power BI Desktop was not used in this preparation, so the visuals, DAX engine behavior, slicer interactions, and a PBIX file have not been tested or verified here.
