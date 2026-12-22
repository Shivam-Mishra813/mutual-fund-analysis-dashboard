# Power BI Dashboard Guide

## 1. Data load
Power BI Desktop > Get data > Text/CSV > `output/dashboard_data.csv` > Load.
Table ka naam `dashboard_data` rahega.

## 2. DAX measures (Modeling > New measure, ek-ek karke)

    Total Schemes = DISTINCTCOUNT(dashboard_data[scheme_name])
    Total AUM (Cr) = SUM(dashboard_data[fund_size_cr])
    Avg 1Y Return = AVERAGE(dashboard_data[returns_1yr])
    Avg 3Y Return = AVERAGE(dashboard_data[returns_3yr])
    Avg Expense Ratio = AVERAGE(dashboard_data[expense_ratio])
    Avg Min SIP = AVERAGE(dashboard_data[min_sip])
    Avg Min Lumpsum = AVERAGE(dashboard_data[min_lumpsum])
    Top AMC = 
        VAR t = TOPN(1, VALUES(dashboard_data[amc_name]), [Avg 3Y Return], DESC)
        RETURN CONCATENATEX(t, dashboard_data[amc_name], ", ")

## 3. Page 1: Overview
- Upar cards: Total Schemes, Total AUM, Avg 3Y Return, Avg Expense Ratio, Avg Min SIP, Avg Min Lumpsum
- Left mein slicers: category, sub_category, amc_name, risk_level, rating
- Donut: category by Total AUM
- Clustered bar: category by Avg 3Y Return
- Column chart: sub_category by Avg Expense Ratio
- Bar: amc_name by Avg 3Y Return (Filters pane > Top N = 10)
- Bar: fund_manager by Total AUM (Top N = 10)

## 4. Page 2: Top 30 Funds
- Page filter: is_top30 = Yes
- Table: rank, scheme_name, amc_name, category, returns_1yr, returns_3yr, expense_ratio, risk_level, score
- Scatter: X = Avg Expense Ratio, Y = Avg 3Y Return, Values = scheme_name, Legend = category
- score column par conditional formatting (data bars)

## 5. Finish
View > Themes se ek theme chuno, `Mutual Fund Dashboard.pbix` save karo aur screenshot lo.
