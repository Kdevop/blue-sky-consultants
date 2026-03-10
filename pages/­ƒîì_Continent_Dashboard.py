import streamlit as st
from utils import get_clean_data, BRAND_PALETTE

st.title("🗺️ Continent Dashboard")

df, error = get_clean_data()

if error:
    st.error(error)
    st.stop()

# Selector
continents = sorted(df["continent"].unique())
selected = st.selectbox("Choose a Continent:", continents)

# Filter
filtered_df = df[df["continent"] == selected].sort_values("weighted_score", ascending=False)

# Metrics
c1, c2 = st.columns(2)
c1.metric("Total Films", len(filtered_df))
c2.metric("Avg Weighted Score", round(filtered_df["weighted_score"].mean(), 2))

# Featured Movie Section
if not filtered_df.empty:
    top_movie = filtered_df.iloc[0]  # Get the top-ranked movie
    
    st.write("---")
    st.subheader(f"🏆 Top Performer in {selected}")
    
    # Create two columns for the "Hero" layout
    hero_col1, hero_col2 = st.columns([1, 2])
    
    with hero_col1:
        if st.checkbox("Show Poster", value=True):
            poster_url = f"https://image.tmdb.org/t/p/w500{top_movie['poster_path']}"
            st.image(poster_url)
            
    with hero_col2:
        st.subheader(f"{top_movie['title']}")
        st.write(f"**Language:** {top_movie['language_name']}")
        st.write(f"**Genre:** {top_movie['primary_genre']}")
        st.write(f"**Release date:** {top_movie['release_date']}")
        st.metric("Weighted Score", top_movie['weighted_score'])
        
        with st.expander("View Synopsis"):
            st.write(top_movie['overview'])
    st.write("---")

# Display
st.subheader(f"Top 10 films in {selected} (ordered by Weighted Score):")
st.dataframe(
    filtered_df[["title", "language_name", "primary_genre", "weighted_score"]].head(10),
    hide_index=True
)

st.subheader("Popularity vs Score")
st.scatter_chart(filtered_df, x="popularity", y="weighted_score", color="primary_genre")

st.subheader(f"Language Performance in {selected}")
lang_comparison = (
    filtered_df.groupby("language_name")["weighted_score"]
    .mean()
    .sort_values(ascending=False)
)

st.bar_chart(lang_comparison, x_label="Language", y_label="Avg. Score", color = BRAND_PALETTE[2])