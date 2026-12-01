# Zomato Restaurant Analytics Dashboard

An interactive Streamlit and Plotly business intelligence dashboard for the cleaned restaurant listings dataset.

## Install

Open PowerShell in the project root (`Zomato-Restaurant-Analytics`) and run:

```powershell
py -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
```

If PowerShell blocks activation for this terminal, run:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.venv\Scripts\Activate.ps1
```

## Launch

From the project root, run:

```powershell
streamlit run dashboard/app.py
```

Streamlit will print a local URL (normally `http://localhost:8501`) and open it in your browser. If port 8501 is already in use:

```powershell
streamlit run dashboard/app.py --server.port 8502
```

The app locates `data/zomato_cleaned.csv` relative to the project root. Launch it from anywhere inside the project tree, but keep the `dashboard` and `data` folders in their project locations.

## Dashboard guide

- **Overview:** six filter-aware KPIs for listings, average rating, average cost for two, total votes, online-order share, and table-booking share. A listing count is a CSV row count; cuisines are never expanded for this KPI.
- **Locations:** top ten locations, location rating comparisons with an adjustable minimum sample, listing-count distribution, and a metric selector for comparing the top locations by listings, ratings, votes, or cost.
- **Cuisines:** top cuisine labels, cuisine-level average ratings, and a popularity comparison. A restaurant with multiple cuisine labels appears under each matching label in these charts, but remains one listing in overall counts.
- **Customer ratings:** numeric rating distribution, ratings by restaurant-type label (at least five rated listings), highest-rated listings subject to a vote threshold, and a rating-vote scatter plot. The vote axis uses `log10(votes + 1)`, which keeps zero-vote listings visible.
- **Price:** cost distribution, average cost by location, cost-versus-rating scatter plot, and Budget/Mid-range/Premium/Unknown cost bands.
- **Orders & booking:** Yes/No/Unknown availability and average ratings by online-order availability. Each comparison displays sample sizes, and unknown flags are separate from No.

The sidebar filters by location, cuisine, rating range, approximate cost range, online ordering, and table booking. Selecting multiple cuisines uses “any selected cuisine” matching; it does not duplicate listings. Users can choose whether missing ratings and costs stay in view. All numeric averages ignore missing values.

## Data and performance notes

- The application reads only the nine columns needed for the dashboard. The large `reviews_list` and `menu_item` columns are not read.
- Pandas loads selected columns in 10,000-row chunks, and Streamlit caches the normalized result by source path, modification time, and file size for later reruns.
- Ratings outside 0–5, negative vote counts, and negative costs are treated as missing. Unexpected Yes/No flag values are treated as unavailable.
- Cost bands are transparent presentation groups: Budget up to INR 300, Mid-range above INR 300 through INR 700, Premium above INR 700, plus Unknown for missing cost.
- The app does not merge same-name records or claim that one listing row is one distinct business.

## Capture a screenshot

1. Start the dashboard and open its local URL in a browser.
2. Select the filters and dashboard tab you want to show.
3. On Windows, press **Win + Shift + S**, then drag over the dashboard area.
4. Save the capture from the Snipping Tool notification. For a full-page image, maximize the browser and capture each section/tab separately.

## Troubleshooting

- **Dataset not found:** launch from the project folder and confirm `data/zomato_cleaned.csv` exists. Do not point the app at the raw CSV.
- **Missing package:** activate `.venv`, then run `pip install -r requirements.txt` again.
- **Port already in use:** add `--server.port 8502` to the launch command.
- **No listings after filtering:** clear one or more filters; leave location and cuisine selections empty to include all options. Turn on the include-missing checkboxes if you want unrated or unpriced rows retained while narrowing ranges.
- **Charts show no rating/cost values:** the current selection may contain only missing values or too few rated records for the chosen sample threshold. Widen filters or lower the threshold.
- **Stale cached data:** use the Streamlit menu (upper-right) and choose **Clear cache**, then reload.

## Validation performed

The app was run with the current cleaned file. Utility checks verify that all 51,717 listings load, multi-cuisine filtering keeps a listing as one row, numeric ranges are enforced, availability percentages use known flags, and empty selections return safely. Streamlit AppTest rendered six KPI cards and 20 Plotly chart elements, and filter interactions were checked. A live local server returned HTTP 200 for its health endpoint and dashboard page.
