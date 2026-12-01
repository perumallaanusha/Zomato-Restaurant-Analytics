# Zomato Restaurant Analytics

An end-to-end data analytics project that explores restaurant listings, customer ratings, votes, cuisines, locations, and pricing patterns using Python, SQL, Power BI, and Streamlit.

## Project Overview

This project analyzes Zomato restaurant data to identify business insights, understand customer preferences, and explore restaurant performance across different locations.

The project includes data cleaning, exploratory data analysis (EDA), SQL analysis, interactive dashboards, and visual reporting.

## Objectives

- Analyze restaurant distribution across locations.
- Identify popular cuisines and restaurant categories.
- Understand customer ratings and voting patterns.
- Analyze online ordering and table booking availability.
- Explore average restaurant costs and pricing patterns.
- Present insights through interactive dashboards and visualizations.

## Technologies Used

- **Python:** Data cleaning, analysis, and visualization.
- **Pandas & NumPy:** Data manipulation.
- **Matplotlib & Seaborn:** Data visualization.
- **MySQL:** Database management and SQL analysis.
- **Power BI:** Interactive business intelligence dashboard.
- **Streamlit:** Interactive analytics application.
- **Jupyter Notebook:** Exploratory data analysis.

## Project Structure

```text
Zomato-Restaurant-Analytics/
│
├── dashboard/
│   ├── app.py
│   └── utils.py
│
├── data/
│   └── Dataset files (not included in GitHub)
│
├── notebooks/
│   └── zomato_eda.ipynb
│
├── powerbi/
│   └── Power BI dashboard documentation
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
│
├── cleaning_summary.md
├── dataset_analysis.md
├── requirements.txt
└── README.md
```

## Key Analysis and Insights

The analysis of 51,717 restaurant listings produced the following insights:

- **Total restaurant listings:** 51,717
- **Known locations:** 93
- **Largest restaurant location:** BTM (5,124 listings)
- **Most represented cuisine:** North Indian (21,085 listings)
- **Average restaurant rating:** 3.70
- **Rating and votes correlation (Pearson):** 0.434
- **Online ordering available:** 30,444 restaurants
- **Table booking available:** 6,449 restaurants
- **Highest average rating among analyzed restaurant types:** Microbrewery (4.37)

These insights help understand restaurant distribution, customer engagement, and dining preferences.

## Project Workflow

1. **Data Cleaning:** Prepared the dataset and handled data quality issues.
2. **Exploratory Data Analysis:** Analyzed restaurant ratings, cuisines, locations, votes, and pricing.
3. **SQL Analysis:** Performed basic and advanced queries using MySQL.
4. **Data Visualization:** Created charts to communicate important findings.
5. **Power BI Dashboard:** Developed an interactive dashboard with filters and visual reports.
6. **Streamlit Application:** Organized an interactive analytics application.

## How to Run

### 1. Clone the repository

```bash
git clone https://github.com/perumallaanusha/Zomato-Restaurant-Analytics.git
cd Zomato-Restaurant-Analytics
```

### 2. Install dependencies

```bash
pip install -r requirements.txt
```

### 3. Run the Jupyter Notebook

```bash
jupyter notebook notebooks/zomato_eda.ipynb
```

### 4. Run the Streamlit application

```bash
streamlit run dashboard/app.py
```

### 5. Execute SQL scripts

- Open MySQL Workbench.
- Create the required database.
- Import the dataset into the database.
- Execute the SQL scripts in the `sql/` folder.

Refer to the SQL documentation for database setup and import instructions.

## Dataset Information

The original and cleaned CSV datasets are not included in this GitHub repository because of their large file sizes.

The Power BI `.pbix` file is also excluded. These files are maintained locally.

## Future Enhancements

- Add more advanced restaurant recommendation analysis.
- Improve interactive dashboard features.
- Explore predictive analytics for restaurant ratings.
- Deploy the Streamlit application online.

## Author

**Anusha Perumalla**

GitHub: https://github.com/perumallaanusha

LinkedIn: https://www.linkedin.com/in/perumalla-anusha

---

*This project was developed as a practical data analytics project using Python, SQL, Power BI, and Streamlit.*
## Power BI Dashboard

The interactive Power BI dashboard provides an overview of restaurant performance, customer ratings, cuisine popularity, location distribution, pricing, online ordering, and table booking.

![Zomato Power BI Dashboard](visualizations/powerbi_dashboard.png)
## Streamlit Dashboard

An interactive web-based analytics dashboard developed using Python and Streamlit to explore Zomato restaurant data.

The dashboard provides key performance indicators, restaurant location analysis, customer rating distribution, and interactive filters for exploring restaurant listings.

![Zomato Streamlit Dashboard](visualizations/streamlit_dashboard.png)