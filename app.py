"""Web dashboard. Run: streamlit run app.py"""
import os
import plotly.express as px
import streamlit as st
from analysis import load_data, summarise, all_tables, to_excel_bytes
from generate_data import main as make_sample

st.set_page_config(page_title="Social Media Performance", layout="wide")
st.title("Social media management and content performance")

upload = st.sidebar.file_uploader("Upload your Excel file", type=["xlsx"])
if not upload and not os.path.exists("social_media_data.xlsx"):
    make_sample()
try:
    df = load_data(upload or "social_media_data.xlsx")
except ValueError as err:
    st.error(str(err))
    st.stop()

for column in ["Platform", "Content_Type", "Campaign"]:
    options = sorted(df[column].dropna().unique())
    chosen = st.sidebar.multiselect(column.replace("_", " "), options, default=options)
    df = df[df[column].isin(chosen)]
if df.empty:
    st.warning("No posts match these filters. Select more options in the sidebar.")
    st.stop()

k = st.columns(5)
k[0].metric("Posts", f"{len(df):,}")
k[1].metric("Reach", f"{df.Reach.sum():,.0f}")
k[2].metric("Engagement", f"{df.Engagement.sum():,.0f}")
k[3].metric("Engagement rate", f"{df.Engagement.sum() / max(df.Reach.sum(), 1) * 100:.2f}%")
k[4].metric("New followers", f"{df.New_Followers.sum():,.0f}")

month = summarise(df, "Month")
month["Followers_Gained"] = month.New_Followers.cumsum()
platform = summarise(df, "Platform")
content = summarise(df, "Content_Type").sort_values("Engagement_Rate")
campaign = summarise(df, "Campaign")
days = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
heat = df.pivot_table(index="Day", columns="Hour", values="Engagement_Rate").reindex(days)

figures = [
    px.line(month, x="Month", y=["Reach", "Impressions"], markers=True, title="Monthly reach and impressions"),
    px.bar(platform, x="Platform", y="Engagement_Rate", color="Platform", title="Engagement rate by platform (%)"),
    px.bar(content, x="Engagement_Rate", y="Content_Type", orientation="h", title="Engagement rate by content type (%)"),
    px.pie(platform, names="Platform", values="Reach", hole=0.5, title="Share of reach by platform"),
    px.imshow(heat, aspect="auto", color_continuous_scale="Teal", title="Best time to post (avg engagement rate)"),
    px.scatter(df, x="Reach", y="Engagement", color="Content_Type", hover_data=["Post_ID"], title="Reach vs engagement"),
    px.area(month, x="Month", y="Followers_Gained", title="Cumulative followers gained"),
    px.bar(campaign, x="Campaign", y=["Likes", "Comments", "Shares", "Saves"], title="Campaign engagement breakdown"),
    px.funnel(x=[df.Impressions.sum(), df.Reach.sum(), df.Engagement.sum(), df.Clicks.sum()],
              y=["Impressions", "Reach", "Engagement", "Clicks"], title="Audience funnel"),
]
left, right = st.columns(2)
for i, fig in enumerate(figures):
    (left if i % 2 == 0 else right).plotly_chart(fig, use_container_width=True)

st.header("Tables")
tables = all_tables(df)
for tab, table in zip(st.tabs([n.replace("_", " ") for n in tables]), tables.values()):
    tab.dataframe(table, use_container_width=True, hide_index=True)
st.download_button("Download Excel report", to_excel_bytes(df), "report.xlsx")
