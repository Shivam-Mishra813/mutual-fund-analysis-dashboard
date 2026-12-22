# Mutual Fund Overview & Insights

**Tech:** Python, Pandas, Scikit-learn, Excel, Power BI

![Dashboard](dashboard.png)

## What it does
- Cleans and analyzes 782 mutual fund schemes
- Ranks the top 30 of 636 eligible funds, comparing each fund within its category
- Creates an Excel report and a Power BI dashboard

## Scoring
3Y return 40%, expense ratio 25%, 1Y return 15%, risk 15%, fund age 5%

## Data cleaning
Removed Debt funds with 3Y return above 20% (suspected data errors) and closed-ended FTP plans.

## Run
1. Download [Mutual Funds India - Detailed](https://www.kaggle.com/datasets/ravibarnawal/mutual-funds-india-detailed)
2. Save it as `data/mutual_funds.csv`
3. `pip install -r requirements.txt`
4. `python main.py`

## Limitations
Ranking is based on past data that may contain errors. This is not investment advice.