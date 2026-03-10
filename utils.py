import streamlit as st
import pandas as pd
import numpy as np
import ast
from genre_map import GENRE_MAP
from Language import get_lang_name, get_continent

BRAND_PALETTE = ["#fff9ef", "#59C9A5", "#4C5F6B", "#922D50", "#501537"]

@st.cache_data(ttl="30")
def get_clean_data():
    df = pd.read_csv("movie_database.csv")

    # Standardize IDs and Names
    df["original_language"] = df["original_language"].fillna("xx").astype(str).str.strip().str.lower()
    df["language_name"] = df["original_language"].apply(get_lang_name)
    df["continent"] = df["original_language"].apply(get_continent)
    df["language_group"] = np.where(df["original_language"] == "en", "English", "Foreign")

    if "genre_ids" in df.columns:
        df["genre_ids"] = df["genre_ids"].apply(lambda x: ast.literal_eval(x) if isinstance(x, str) else x)

        df["genres_list"] = df["genre_ids"].apply(
            lambda g: [GENRE_MAP.get(i, "Unknown") for i in g] if isinstance(g, list) else ["Unknown"]
        )

        df["primary_genre"] = df["genres_list"].apply(lambda x: x[0] if len(x) > 0 else "Unknown")

    if "weighted_score" not in df.columns:
        df = df.dropna(subset=["popularity", "vote_average", "vote_count"])
        pop_norm = (df["popularity"] - df["popularity"].min()) / (df["popularity"].max() - df["popularity"].min())
        vote_norm = np.log1p(df["vote_count"]) / np.log1p(df["vote_count"]).max()

        df["weighted_score"] = ((0.3 * pop_norm) + (0.4 * (df["vote_average"] / 10)) + (0.3 * vote_norm)) * 100
        df["weighted_score"] = df["weighted_score"].round(2)

    return df, None