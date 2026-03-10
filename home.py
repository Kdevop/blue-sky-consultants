import streamlit as st
from utils import get_clean_data, BRAND_PALETTE
import os
import datetime
import plotly.express as px

st.set_page_config(page_title="TMDB Foreign Movie Analysis")

# Fetch Data
df, error = get_clean_data()

if error:
    st.error(error)
    st.stop()

# Header
st.title("🎬 TMDB Foreign Language Movie Analysis")
st.caption(f"Tracking {len(df)} movies. Data refreshes every week.")

# Data Tables
col1, col2 = st.columns(2)

# Create the filtered dataframes
foreign_df = df[df["language_group"] == "Foreign"].sort_values("weighted_score", ascending=False)
english_df = df[df["language_group"] == "English"].sort_values("weighted_score", ascending=False)

with col1:
    st.subheader("🌏 Top 15 Foreign Language Films")
    st.dataframe(
        foreign_df[["title", "primary_genre", "weighted_score"]].head(15),
        hide_index=True
    )

with col2:
    st.subheader("🇬🇧 Top 15 English Films")
    st.dataframe(
        english_df[["title", "primary_genre", "weighted_score"]].head(15),
        hide_index=True
    )
st.write("---")

# Metric Highlight
avg_diff = round(
    df[df["language_group"] == "Foreign"]["weighted_score"].mean() -
    df[df["language_group"] == "English"]["weighted_score"].mean(), 2
)
st.metric("Avg Weighted Score Advantage (Foreign Language vs English)", f"{avg_diff} pts")
# Charts
st.write("---")
col_a, col_b = st.columns(2)

with col_a:
    st.subheader("Avg Score by Group")
    dist_df = df.groupby("language_group")["weighted_score"].mean()
    st.bar_chart(
    dist_df, 
    color=BRAND_PALETTE[2:3]
)

with col_b:
    st.subheader("Score vs Popularity (Foreign Language)")
    st.scatter_chart(
        foreign_df, 
        x="popularity", 
        y="weighted_score",
        color="primary_genre"
    )

st.write('----')
st.subheader("Continent Breakdown")
st.caption("Size = Movie Volume | Color = Average Exploit Score")

tree_df = df.groupby("continent").agg({
    "weighted_score": "mean",
    "title": "count"
}).reset_index()

fig = px.treemap(
    tree_df,
    path=["continent"],
    values="title",
    color="weighted_score",
    color_continuous_scale=BRAND_PALETTE
)
fig.update_layout(colorway = BRAND_PALETTE)

st.plotly_chart(fig)


st.write("---")
st.subheader("Genre Breakdown: All Movies")

genre_counts = df.groupby("primary_genre").size()

st.bar_chart(
    genre_counts,
    x_label="Primary Genre",
    y_label="No. of Movies",
    color=BRAND_PALETTE[4]  #
)