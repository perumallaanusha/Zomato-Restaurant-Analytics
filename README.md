## Live Dashboard

Explore the deployed Zomato Restaurant Analytics dashboard:

[**Open Live Dashboard**](https://perumallaanusha-zomato-restaurant-analytics-dashboardapp-vonieh.streamlit.app/)

# Zomato Restaurant Analytics

An end-to-end data analytics project that transforms Zomato restaurant data into meaningful business insights using Python, SQL, MySQL, Power BI, and Streamlit.

## Project Overview

Zomato Restaurant Analytics is an end-to-end data analytics project developed to analyze restaurant listings, customer ratings, cuisine preferences, pricing patterns, and service availability in Bengaluru.

The project combines Python-based data cleaning and exploratory data analysis, MySQL-based database querying, Power BI business intelligence reporting, and an interactive Streamlit application.

It helps identify restaurant distribution patterns, customer preferences, popular cuisines, pricing trends, and digital service availability.

## Project Objectives

- Analyze restaurant distribution across locations.
- Identify popular cuisines and restaurant categories.
- Understand customer ratings and voting patterns.
- Analyze online ordering and table booking availability.
- Explore restaurant costs and pricing patterns.
- Build interactive dashboards for business insights.

## Key Features

- Data cleaning and preprocessing using Python and Pandas.
- Exploratory Data Analysis (EDA) with statistical analysis.
- Data visualization using Matplotlib and Seaborn.
- MySQL database creation and analytical SQL queries.
- Restaurant performance analysis by location and restaurant type.
- Cuisine popularity and customer rating analysis.
- Pricing and average cost analysis.
- Online ordering and table booking analysis.
- Interactive Power BI dashboard with KPI cards, charts, and filters.
- Streamlit web application with interactive filters and analytics.

## Technologies Used

| Technology | Purpose |
|---|---|
| Python | Data cleaning and analysis |
| Pandas & NumPy | Data manipulation |
| Matplotlib & Seaborn | Data visualization |
| MySQL | Database management and SQL analysis |
| Power BI | Interactive business intelligence dashboard |
| Streamlit | Interactive analytics application |
| Jupyter Notebook | Exploratory data analysis |
| Git & GitHub | Version control and project hosting |

## Project Structure

```text
Zomato-Restaurant-Analytics/
│
├── dashboard/
│   ├── app.py
│   ├── utils.py
│   └── README.md
│
├── data/
│   └── Dataset files (excluded from GitHub)
│
├── notebooks/
│   └── zomato_eda.ipynb
│
├── powerbi/
│   └── Power BI documentation
│
├── reports/
│   └── eda_insights.md
│
├── sql/
│   ├── 01_database_setup.sql
│   ├── 02_data_analysis.sql
│   └── 03_advanced_analysis.sql
│
├── src/
│
├── visualizations/
│   ├── EDA visualization images
│   ├── powerbi_dashboard.png
│   └── streamlit_dashboard.png
│
├── cleaning_summary.md
├── dataset_analysis.md
├── requirements.txt
└── README.md
```

## Key Analysis and Business Insights

The analysis of 51,717 restaurant listings produced the following insights:

- **Total restaurant listings:** 51,717
- **Known locations:** 93
- **Largest restaurant location:** BTM (5,124 listings)
- **Most represented cuisine:** North Indian (21,085 listings)
- **Average restaurant rating:** 3.70
- **Rating and votes Pearson correlation:** 0.434
- **Online ordering available:** 30,444 listings (58.87%)
- **Table booking available:** 6,449 listings (12.47%)
- **Highest average rating among analyzed restaurant types:** Microbrewery (4.37)

These findings help understand restaurant distribution, customer engagement, cuisine preferences, and dining trends.

## SQL Analysis Highlights

Performed SQL analysis using MySQL on 51,717 restaurant listings.

The SQL analysis covers:

- Restaurant distribution across different locations.
- Top restaurant locations based on listing counts.
- Popular cuisines and restaurant categories.
- Restaurant ratings and customer voting patterns.
- Online ordering and table booking availability.
- Average cost analysis across restaurant categories.
- Price-band analysis.
- Advanced statistical analysis and rating-vote correlation.

### Selected SQL Findings

| Analysis | Result |
|---|---:|
| Total restaurant listings | 51,717 |
| BTM restaurant listings | 5,124 |
| North Indian cuisine listings | 21,085 |
| Online ordering available | 30,444 (58.87%) |
| Table booking available | 6,449 (12.47%) |
| Microbrewery average rating | 4.37 |
| Rating-vote Pearson correlation | 0.434 |

The SQL scripts are available in the `sql/` directory.

## Power BI Dashboard

An interactive business intelligence dashboard developed to analyze restaurant performance, customer ratings, cuisine popularity, location distribution, pricing, online ordering, and table booking.

![Zomato Power BI Dashboard](visualizations/powerbi_dashboard.png)

## Streamlit Dashboard

An interactive web-based analytics dashboard developed using Python and Streamlit.

The application provides key performance indicators, restaurant location analysis, customer rating distribution, and interactive filters for exploring restaurant listings.

![Zomato Streamlit Dashboard](visualizations/streamlit_dashboard.png)

## Installation and Execution

### Prerequisites

- Python 3.10 or compatible version
- MySQL 8.0 or later
- MySQL Workbench
- Power BI Desktop
- Git

### Step 1: Clone the Repository

```bash
git clone https://github.com/perumallaanusha/Zomato-Restaurant-Analytics.git
cd Zomato-Restaurant-Analytics
```

### Step 2: Create a Python Environment

```bash
python -m venv venv
```

Activate the environment on Windows:

```powershell
venv\Scripts\activate
```

Install the required dependencies:

```bash
pip install -r requirements.txt
```

### Step 3: Add the Dataset

Place the cleaned dataset inside the `data/` directory:

```text
data/zomato_cleaned.csv
```

The dataset is not included in GitHub because of its large file size.

### Step 4: Run Exploratory Data Analysis

```bash
jupyter notebook notebooks/zomato_eda.ipynb
```

### Step 5: Run the Streamlit Dashboard

```bash
streamlit run dashboard/app.py
```

Open the local URL displayed in the terminal, usually:

```text
http://localhost:8501
```

### Step 6: Execute SQL Analysis

1. Open MySQL Workbench.
2. Create the `zomato_analytics` database.
3. Follow the database setup instructions in `sql/01_database_setup.sql`.
4. Import the dataset using the documented staging-table import process.
5. Execute `02_data_analysis.sql`.
6. Execute `03_advanced_analysis.sql`.

### Step 7: Explore the Power BI Dashboard

Open the Power BI `.pbix` file locally using Power BI Desktop.

The Power BI file is maintained locally and is not included in GitHub because of its large size.

## Dataset Information

The project uses Zomato restaurant listing data containing information about restaurant locations, cuisines, ratings, votes, pricing, online ordering, and table booking.

The original and cleaned CSV datasets are excluded from this GitHub repository because of their large file sizes.

The Power BI `.pbix` file is also excluded. These files are maintained locally.

## Future Enhancements

- Develop advanced restaurant recommendation features.
- Explore predictive analytics for restaurant ratings.
- Improve interactive dashboard capabilities.
- Deploy the Streamlit application online.

## Author

**Anusha Perumalla**

- **GitHub:** https://github.com/perumallaanusha
- **LinkedIn:** https://www.linkedin.com/in/perumalla-anusha

---

*Developed as a practical end-to-end data analytics project using Python, SQL, Power BI, and Streamlit.*