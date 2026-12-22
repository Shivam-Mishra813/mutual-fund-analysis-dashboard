"""Mutual Fund Overview & Insights - Part 1: cleaning, EDA, scoring, Top 30.

Run:     python part1_analysis.py
Input:   data/mutual_funds.csv
Output:  output/ folder
Install: pip install pandas scikit-learn matplotlib openpyxl
"""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
from sklearn.preprocessing import MinMaxScaler

INPUT = Path("data/mutual_funds.csv")
OUT = Path("output")

REQUIRED = ["scheme_name", "amc_name", "category", "expense_ratio",
            "returns_1yr", "returns_3yr", "risk_level", "fund_age_yr"]
NUMERIC = ["min_sip", "min_lumpsum", "expense_ratio", "fund_size_cr",
           "fund_age_yr", "sortino", "alpha", "sd", "beta", "sharpe",
           "risk_level", "rating", "returns_1yr", "returns_3yr", "returns_5yr"]

# Weights ka total 1.0 hai. True = zyada value achhi, False = kam value achhi
WEIGHTS = {
    "returns_3yr":   (0.40, True),
    "returns_1yr":   (0.15, True),
    "expense_ratio": (0.25, False),
    "risk_level":    (0.15, False),
    "fund_age_yr":   (0.05, True),
}


def load_data(path: Path) -> pd.DataFrame:
    df = pd.read_csv(path)
    df.columns = df.columns.str.strip().str.lower().str.replace(" ", "_")
    missing = [c for c in REQUIRED if c not in df.columns]
    if missing:
        raise ValueError(f"CSV mein ye columns nahi mile: {missing}")
    return df


def clean_data(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    for col in df.select_dtypes(include=["object", "string"]).columns:
        df[col] = df[col].str.strip()

    # "-" ya "NA" jaisi values NaN ban jayengi
    for col in [c for c in NUMERIC if c in df.columns]:
        df[col] = pd.to_numeric(df[col], errors="coerce")

    df = df.dropna(subset=["scheme_name", "category"])
    df = df.drop_duplicates(subset="scheme_name")

        # Data error: in Debt funds ka 3Y return namumkin had tak zyada hai
    df = df[~((df["category"] == "Debt") & (df["returns_3yr"] > 20))]

        # FTP closed-ended hote hain, unme ab invest nahi kar sakte
    df = df[~df["scheme_name"].str.contains("FTP")]

    # Expense aur risk ko category median se bharo.
    # Returns ko kabhi fill nahi karte, warna fake performance ban jayegi.
    for col in ["expense_ratio", "risk_level", "fund_age_yr"]:
        df[col] = df[col].fillna(df.groupby("category")[col].transform("median"))
    return df.reset_index(drop=True)


def run_eda(df: pd.DataFrame) -> None:
    print("\nShape:", df.shape)
    print("\nMissing values:\n", df.isna().sum()[lambda s: s > 0])
    df.describe().T.round(2).to_csv(OUT / "summary_statistics.csv")

    summary = df.groupby("category").agg(
        schemes=("scheme_name", "count"),
        avg_return_1yr=("returns_1yr", "mean"),
        avg_return_3yr=("returns_3yr", "mean"),
        avg_expense=("expense_ratio", "mean"),
    ).round(2)
    summary.to_csv(OUT / "category_summary.csv")
    print("\nCategory summary:\n", summary)

    fig, axes = plt.subplots(1, 3, figsize=(16, 4.5))
    df["expense_ratio"].plot.hist(bins=30, ax=axes[0], title="Expense Ratio (%)")
    summary["avg_return_3yr"].plot.barh(ax=axes[1], title="Avg 3Y Return (%)")
    axes[2].scatter(df["expense_ratio"], df["returns_3yr"], s=10, alpha=0.5)
    axes[2].set(title="Expense vs 3Y Return", xlabel="Expense (%)",
                ylabel="3Y Return (%)")
    fig.tight_layout()
    fig.savefig(OUT / "eda_charts.png", dpi=150)
    plt.close(fig)


def min_max(series: pd.Series) -> pd.Series:
    values = MinMaxScaler().fit_transform(series.to_frame())
    return pd.Series(values[:, 0], index=series.index)


def score_funds(df: pd.DataFrame) -> pd.DataFrame:
    # Eligible: 3Y data ho aur 1Y return positive ho
    eligible = df.dropna(subset=list(WEIGHTS))
    eligible = eligible[eligible["returns_1yr"] > 0].copy()

    # Har category ke andar scale karo, taaki Debt ki Equity se seedhi takkar na ho
    score = pd.Series(0.0, index=eligible.index)
    for col, (weight, higher_is_better) in WEIGHTS.items():
        scaled = eligible.groupby("category")[col].transform(min_max)
        score += weight * (scaled if higher_is_better else 1 - scaled)

    eligible["score"] = (score * 100).round(2)
    return eligible.sort_values(
        ["score", "returns_3yr"], ascending=False).reset_index(drop=True)


def main() -> None:
    OUT.mkdir(exist_ok=True)
    df = clean_data(load_data(INPUT))
    run_eda(df)

    ranked = score_funds(df)
    top30 = ranked.head(30).copy()
    top30.insert(0, "rank", range(1, len(top30) + 1))

    df.to_csv(OUT / "cleaned_mutual_funds.csv", index=False)
    ranked.to_csv(OUT / "scored_funds.csv", index=False)
    top30.to_excel(OUT / "top_30_mutual_funds.xlsx", index=False)

    print(f"\nTotal schemes analyzed: {len(df)} | Eligible: {len(ranked)}")
    print(top30[["rank", "scheme_name", "category", "score"]]
          .to_string(index=False))


if __name__ == "__main__":
    main()
