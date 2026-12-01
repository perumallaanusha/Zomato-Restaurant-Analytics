# Power BI DAX Measures and Calculated Columns

These formulas assume the model described in `PowerBI_Setup_Guide.md`:

- `Restaurants`: exactly one row per CSV listing, with an import-generated `ListingID`.
- `RestaurantCuisineBridge`: distinct `ListingID`/`Cuisine` pairs.
- `DimCuisine`: one row per cuisine label.

The Power Query rename map is `name` → `RestaurantName`, `online_order` → `OnlineOrder`, `book_table` → `BookTable`, `rate` → `Rating`, `votes` → `Votes`, `location` → `Location`, `rest_type` → `RestaurantType`, `cuisines` → `Cuisines`, and `approx_cost_for_two_people` → `ApproxCostForTwo`.

## Core KPI measures

Create these with **Modeling → New measure**, selecting the `Restaurants` table first. These measures retain report filters. `AVERAGE` ignores blank ratings and costs; `SUM` ignores blank votes.

### Total Restaurant Listings

```DAX
Total Restaurant Listings =
COUNTROWS ( Restaurants )
```

Counts rows in the one-row-per-listing fact table. It does not count cuisine bridge rows, so multi-cuisine listings are not multiplied.

### Average Restaurant Rating

```DAX
Average Restaurant Rating =
AVERAGE ( Restaurants[Rating] )
```

Returns the average numeric rating among listings with a rating. Blank ratings remain excluded, not treated as zero.

### Average Approximate Cost for Two

```DAX
Average Approximate Cost for Two =
AVERAGE ( Restaurants[ApproxCostForTwo] )
```

Returns the average available source cost. The CSV has no currency-code field; if you label the values as INR, document that as a dataset convention/assumption.

### Total Votes

```DAX
Total Votes =
SUM ( Restaurants[Votes] )
```

Adds available vote counts under the active filter context.

### Total Rated Restaurants

```DAX
Total Rated Restaurants =
COUNT ( Restaurants[Rating] )
```

Counts numeric ratings. Because `Restaurants` has one row per listing, this is the number of rated listings.

### Restaurant Count by Location

```DAX
Restaurant Count by Location =
[Total Restaurant Listings]
```

Use this measure in a visual with `Restaurants[Location]` as its category. The location filter context supplies the per-location count.

### Average Rating by Location

```DAX
Average Rating by Location =
[Average Restaurant Rating]
```

Use with `Restaurants[Location]`; each category gets its own average and blanks are ignored.

## Ordering and booking measures

Add the following calculated columns to `Restaurants` with **Modeling → New column**. They preserve missing flags as an explicit display category.

```DAX
OnlineOrderStatus =
COALESCE ( Restaurants[OnlineOrder], "Unknown" )
```

```DAX
TableBookingStatus =
COALESCE ( Restaurants[BookTable], "Unknown" )
```

Use these status columns for slicers and availability charts. `Unknown` is distinct from `No`.

### Online Ordering Percentage

```DAX
Online Ordering Percentage =
VAR KnownOrderListings =
    CALCULATE (
        [Total Restaurant Listings],
        REMOVEFILTERS ( Restaurants[OnlineOrderStatus] ),
        Restaurants[OnlineOrderStatus] IN { "Yes", "No" }
    )
VAR OnlineOrderListings =
    CALCULATE (
        [Total Restaurant Listings],
        REMOVEFILTERS ( Restaurants[OnlineOrderStatus] ),
        Restaurants[OnlineOrderStatus] = "Yes"
    )
RETURN
    DIVIDE ( OnlineOrderListings, KnownOrderListings )
```

Calculates Yes listings divided by listings with a known Yes/No value. It ignores the online-order status slicer itself so selecting Yes does not make the adoption KPI jump to 100%; other filters such as location, cuisine, rating, and cost still apply. Format as Percentage.

### Table Booking Percentage

```DAX
Table Booking Percentage =
VAR KnownBookingListings =
    CALCULATE (
        [Total Restaurant Listings],
        REMOVEFILTERS ( Restaurants[TableBookingStatus] ),
        Restaurants[TableBookingStatus] IN { "Yes", "No" }
    )
VAR BookingListings =
    CALCULATE (
        [Total Restaurant Listings],
        REMOVEFILTERS ( Restaurants[TableBookingStatus] ),
        Restaurants[TableBookingStatus] = "Yes"
    )
RETURN
    DIVIDE ( BookingListings, KnownBookingListings )
```

Uses only known Yes/No values in the denominator and ignores its own booking-status slicer while respecting the other slicers. Format as Percentage.

### Availability counts and share by status

```DAX
Online Order Listings by Status =
[Total Restaurant Listings]
```

```DAX
Online Order Share by Status =
DIVIDE (
    [Total Restaurant Listings],
    CALCULATE (
        [Total Restaurant Listings],
        REMOVEFILTERS ( Restaurants[OnlineOrderStatus] )
    )
)
```

```DAX
Table Booking Listings by Status =
[Total Restaurant Listings]
```

```DAX
Table Booking Share by Status =
DIVIDE (
    [Total Restaurant Listings],
    CALCULATE (
        [Total Restaurant Listings],
        REMOVEFILTERS ( Restaurants[TableBookingStatus] )
    )
)
```

Use these in charts with the matching status as the category. The share measures show Yes/No/Unknown as portions of the currently filtered listing population. Format the share measures as Percentage.

### Average Rating by Online Order Status

```DAX
Average Rating by Online Order Status =
[Average Restaurant Rating]
```

### Average Rating by Table Booking Status

```DAX
Average Rating by Table Booking Status =
[Average Restaurant Rating]
```

Use each with its status column on the chart axis and `Total Rated Restaurants` as the sample-size tooltip.

## Cuisine measures

These measures require the cuisine bridge and relationships described in the setup guide.

### Cuisine Listing Count / Cuisine Popularity

```DAX
Cuisine Listing Count =
DISTINCTCOUNT ( RestaurantCuisineBridge[ListingID] )
```

```DAX
Cuisine Popularity =
[Cuisine Listing Count]
```

Counts distinct listings attached to each cuisine. A listing can count in more than one cuisine category, but only once within a given label.

### Average Rating by Cuisine

```DAX
Average Rating by Cuisine =
[Average Restaurant Rating]
```

Put `DimCuisine[Cuisine]` on the visual axis. The bridge relationship filters the one-row-per-listing `Restaurants` table, so a listing is not repeated in the rating average for a cuisine.

## Location and comparison measures

### Rating Difference from Location Average

```DAX
Rating Difference from Location Average =
VAR CurrentAverage =
    [Average Restaurant Rating]
VAR LocationBaseline =
    CALCULATE (
        [Average Restaurant Rating],
        REMOVEFILTERS ( Restaurants[Location] )
    )
RETURN
    CurrentAverage - LocationBaseline
```

Shows the current category's rating difference from the all-location baseline under the remaining filters. Format as a decimal number. This is a descriptive comparison, not a causal effect.

## Customer and price distribution columns

Create these calculated columns to make distributions and scatter plots easier to read.

### Rating Band

```DAX
Rating Band =
VAR RatingValue = Restaurants[Rating]
RETURN
    SWITCH (
        TRUE (),
        ISBLANK ( RatingValue ), "Unrated",
        RatingValue < 2.0, "Below 2.0",
        RatingValue < 3.0, "2.0 to <3.0",
        RatingValue < 4.0, "3.0 to <4.0",
        "4.0 to 5.0"
    )
```

### Rating Band Sort

```DAX
Rating Band Sort =
SWITCH (
    Restaurants[Rating Band],
    "Below 2.0", 1,
    "2.0 to <3.0", 2,
    "3.0 to <4.0", 3,
    "4.0 to 5.0", 4,
    "Unrated", 5,
    99
)
```

In **Column tools → Sort by column**, select `Rating Band Sort` for `Rating Band`.

### Cost Band

```DAX
Cost Band =
VAR CostValue = Restaurants[ApproxCostForTwo]
RETURN
    SWITCH (
        TRUE (),
        ISBLANK ( CostValue ), "Unknown",
        CostValue <= 300, "Budget (<= 300)",
        CostValue <= 700, "Mid-range (> 300 to 700)",
        "Premium (> 700)"
    )
```

These bands are dashboard groupings, not categories present in the CSV. Missing cost stays Unknown.

### Cost Bin for Distribution

```DAX
Cost Bin =
VAR CostValue = Restaurants[ApproxCostForTwo]
VAR BinStart = INT ( CostValue / 100 ) * 100
RETURN
    IF (
        ISBLANK ( CostValue ),
        "Unknown",
        FORMAT ( BinStart, "0" ) & " to " & FORMAT ( BinStart + 99, "0" )
    )
```

This creates INR 100-wide bins for the cost distribution. If the final report labels cost as INR, the bin labels use the same assumption. Hide `Unknown` from the numeric histogram and show it separately if needed.

### Cost Bin Sort

```DAX
Cost Bin Sort =
IF (
    ISBLANK ( Restaurants[ApproxCostForTwo] ),
    999999,
    INT ( Restaurants[ApproxCostForTwo] / 100 ) * 100
)
```

Sort `Cost Bin` by `Cost Bin Sort` in **Column tools**.

### Votes Log10

```DAX
Votes Log10 =
IF (
    ISBLANK ( Restaurants[Votes] ),
    BLANK (),
    LOG ( Restaurants[Votes] + 1, 10 )
)
```

`+ 1` allows zero-vote listings to remain on a log-like axis. Use this calculated column as the scatter chart X value and show raw Votes in the tooltip.

## Formatting

- Set `Average Restaurant Rating` and rating difference to 2 decimal places.
- Set `Average Approximate Cost for Two` to 0 or 2 decimal places, based on the desired source precision.
- Set vote/listing counts to whole numbers with thousands separators.
- Set percentage measures to Percentage with 1 decimal place.
- Keep all measures in a display folder such as `KPIs`, `Location`, `Cuisine`, `Operations`, and `Distribution` if you want a tidy Fields pane.
