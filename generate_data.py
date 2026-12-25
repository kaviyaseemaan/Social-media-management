"""Creates sample data: social_media_data.xlsx (run once)."""
import numpy as np
import pandas as pd
from openpyxl.worksheet.table import Table, TableStyleInfo


def style_sheet(ws, name):
    """Turn a sheet into a real Excel table with readable column widths."""
    table = Table(displayName=name, ref=ws.dimensions)
    table.tableStyleInfo = TableStyleInfo(name="TableStyleMedium2", showRowStripes=True)
    ws.add_table(table)
    for col in ws.columns:
        ws.column_dimensions[col[0].column_letter].width = 18


def main():
    rng = np.random.default_rng(42)
    n = 500
    reach = rng.integers(800, 50000, n)
    platform = rng.choice(["Instagram", "Facebook", "YouTube", "LinkedIn", "X"], n)
    content = rng.choice(["Reel", "Image", "Carousel", "Video", "Text"], n)
    boost = np.where(content == "Reel", 1.5, np.where(content == "Text", 0.7, 1.0))
    likes = (reach * rng.uniform(0.02, 0.09, n) * boost).astype(int)

    df = pd.DataFrame({
        "Post_ID": [f"P{i:04d}" for i in range(1, n + 1)],
        "Date": pd.to_datetime("2026-01-01") + pd.to_timedelta(rng.integers(0, 334, n), "D"),
        "Hour": rng.integers(8, 23, n),
        "Platform": platform,
        "Content_Type": content,
        "Campaign": rng.choice(["Festive Sale", "Product Launch", "Brand Awareness", "Contest"], n),
        "Reach": reach,
        "Impressions": (reach * rng.uniform(1.1, 1.8, n)).astype(int),
        "Likes": likes,
        "Comments": (likes * rng.uniform(0.03, 0.15, n)).astype(int),
        "Shares": (likes * rng.uniform(0.02, 0.20, n)).astype(int),
        "Saves": (likes * rng.uniform(0.02, 0.12, n)).astype(int),
        "Clicks": (reach * rng.uniform(0.005, 0.04, n)).astype(int),
        "New_Followers": (reach * rng.uniform(0.001, 0.008, n)).astype(int),
    }).sort_values("Date")

    with pd.ExcelWriter("social_media_data.xlsx", engine="openpyxl") as writer:
        df.to_excel(writer, sheet_name="Posts", index=False)
        style_sheet(writer.sheets["Posts"], "Posts")
    print("Created social_media_data.xlsx")


if __name__ == "__main__":
    main()
