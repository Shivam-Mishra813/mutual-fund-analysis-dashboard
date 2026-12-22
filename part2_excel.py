"""Part 2: formatted Excel report + Power BI ke liye ek single data file."""
import pandas as pd
from openpyxl.formatting.rule import ColorScaleRule
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter

from part1_analysis import OUT


def style_sheet(ws) -> None:
    for cell in ws[1]:
        cell.font = Font(bold=True, color="FFFFFF")
        cell.fill = PatternFill("solid", fgColor="1F4E78")
        cell.alignment = Alignment(horizontal="center", vertical="center")
    ws.freeze_panes = "A2"
    ws.auto_filter.ref = ws.dimensions
    for i, column in enumerate(ws.columns, start=1):
        width = max(len(str(c.value or "")) for c in column)
        ws.column_dimensions[get_column_letter(i)].width = min(width + 3, 55)


def main() -> None:
    df = pd.read_csv(OUT / "cleaned_mutual_funds.csv")
    ranked = pd.read_csv(OUT / "scored_funds.csv")
    summary = pd.read_csv(OUT / "category_summary.csv")
    ranked.insert(0, "rank", range(1, len(ranked) + 1))

    with pd.ExcelWriter(OUT / "mutual_fund_report.xlsx", engine="openpyxl") as writer:
        ranked.head(30).to_excel(writer, sheet_name="Top 30", index=False)
        summary.to_excel(writer, sheet_name="Category Summary", index=False)
        ranked.to_excel(writer, sheet_name="All Scored Funds", index=False)
        for ws in writer.sheets.values():
            style_sheet(ws)
        top = writer.sheets["Top 30"]
        col = get_column_letter(ranked.columns.get_loc("score") + 1)
        top.conditional_formatting.add(
            f"{col}2:{col}{top.max_row}",
            ColorScaleRule(start_type="min", start_color="F8F9FA",
                           end_type="max", end_color="63BE7B"))

    # Power BI: ek hi table, relationship banane ki zaroorat nahi
    data = df.merge(ranked[["scheme_name", "rank", "score"]],
                    on="scheme_name", how="left")
    data["is_top30"] = data["rank"].le(30).map({True: "Yes", False: "No"})
    data.to_csv(OUT / "dashboard_data.csv", index=False, encoding="utf-8-sig")
    print("\nExcel report aur dashboard_data.csv ban gaye:", OUT.resolve())


if __name__ == "__main__":
    main()
