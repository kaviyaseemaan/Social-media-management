"""Loading, cleaning and summary tables. Run directly to export report.xlsx."""
import io
import pandas as pd
from generate_data import style_sheet

METRICS = ["Reach", "Impressions", "Likes", "Comments", "Shares", "Saves", "Clicks", "New_Followers"]
REQUIRED = ["Post_ID", "Date", "Hour", "Platform", "Content_Type", "Campaign"] + METRICS
# If your Excel uses different headings, map them here: "Your heading": "Name above"
RENAME = {}


def load_data(source="social_media_data.xlsx"):
    df = pd.read_excel(source).rename(columns=RENAME)
    missing = [c for c in REQUIRED if c not in df.columns]
    if missing:
        raise ValueError(f"Missing columns: {', '.join(missing)}")
    df["Date"] = pd.to_datetime(df["Date"], errors="coerce")
    df = df.dropna(subset=["Date"]).drop_duplicates("Post_ID")
    df[METRICS] = df[METRICS].apply(pd.to_numeric, errors="coerce").fillna(0)
    df["Engagement"] = df[["Likes", "Comments", "Shares", "Saves"]].sum(axis=1)
    df["Engagement_Rate"] = (df["Engagement"] / df["Reach"].where(df["Reach"] > 0) * 100).round(2)
    df["Month"] = df["Date"].dt.strftime("%Y-%m")
    df["Day"] = df["Date"].dt.day_name()
    return df


def summarise(df, by):
    cols = METRICS + ["Engagement"]
    out = df.groupby(by, as_index=False)[cols].sum()
    out["Engagement_Rate"] = (out["Engagement"] / out["Reach"].where(out["Reach"] > 0) * 100).round(2)
    return out


def all_tables(df):
    return {
        "Platform_Summary": summarise(df, "Platform"),
        "Content_Summary": summarise(df, "Content_Type"),
        "Campaign_Summary": summarise(df, "Campaign"),
        "Monthly_Summary": summarise(df, "Month"),
        "Top_10_Posts": df.nlargest(10, "Engagement")[
            ["Post_ID", "Platform", "Content_Type", "Reach", "Engagement", "Engagement_Rate"]],
    }


def to_excel_bytes(df):
    buffer = io.BytesIO()
    with pd.ExcelWriter(buffer, engine="openpyxl") as writer:
        for name, table in all_tables(df).items():
            table.to_excel(writer, sheet_name=name, index=False)
            style_sheet(writer.sheets[name], name)
    return buffer.getvalue()


if __name__ == "__main__":
    with open("report.xlsx", "wb") as f:
        f.write(to_excel_bytes(load_data()))
    print("Created report.xlsx")
