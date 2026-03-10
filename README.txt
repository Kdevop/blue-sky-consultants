================================================================================
TMDB FOREIGN LANGUAGE MOVIE ANALYSIS DASHBOARD
================================================================================

OVERVIEW
--------
This project is a Streamlit-based data analysis dashboard that collects movie 
data from The Movie Database (TMDB) API, processes it, and visualizes insights 
about foreign language films compared to English films. The dashboard includes 
weighted scoring, genre analysis, and continent-based breakdowns.


REQUIREMENTS
------------
Installation Command to install the required libraries:
  pip install -r requirements.txt

  Or manually:
  pip install streamlit pandas numpy requests plotly prefect python-dotenv

Required Python Packages:
  - streamlit
  - pandas
  - numpy
  - requests
  - plotly
  - prefect
  - python-dotenv

Installation Command:
  pip install streamlit pandas numpy requests plotly prefect python-dotenv

Python Version:
  Python 3.11 or higher recommended


SETUP INSTRUCTIONS
------------------
1. API Key Configuration:
   - You need a TMDB API key to collect movie data
   - Get your free API key at: https://www.themoviedb.org/settings/api
   - Copy the .env.example file and rename it to .env:
     copy .env.example .env
   - Open the .env file and replace 'your_api_key_here' with your actual API key
   - The .env file format should be:
     API_KEY = 'your_actual_api_key_here'
   - IMPORTANT: Never commit the .env file to version control (it's protected by .gitignore)


2. Generate Movie Database:
   - Before running the dashboard, you must first collect the movie data
   - Run the data collection pipeline:
     python clean_and_process.py
   - This will create a file called 'movie_database.csv'
   - The script collects data from TMDB API for multiple languages
   - Default setting: 1 page per language (20 movies per page)
   - To collect more data, edit the 'page_limit' variable in clean_and_process.py
   - Warning: Higher page limits will make more API calls and take longer

3. Verify Data Collection:
   - After running clean_and_process.py, check that movie_database.csv exists
   - The file should contain movie data with columns like title, popularity, 
     vote_average, weighted_score, etc.


RUNNING THE DASHBOARD
----------------------
Once you have movie_database.csv generated:

1. Start the Streamlit dashboard:
   streamlit run home.py

2. Your default web browser should open automatically
   - If not, navigate to: http://localhost:8501

3. The dashboard will display:
   - Top foreign language and English films
   - Score comparisons and metrics
   - Interactive charts and visualizations
   - Continent-based analysis


DASHBOARD FEATURES
------------------
Main Page (home.py):
  - Top 15 foreign language films vs top 15 English films
  - Average weighted score comparison
  - Score distribution by language group
  - Popularity vs score scatter plot
  - Continent breakdown treemap
  - Genre distribution across all movies

Continent Dashboard (pages/­ƒîì_Continent_Dashboard.py):
  - Filter movies by continent
  - View top performer with poster and details
  - Top 10 films per continent
  - Language performance comparison within continents
  - Interactive visualizations


FILE DESCRIPTIONS
-----------------
clean_and_process.py:
  - Main data collection and processing pipeline
  - Fetches movie data from TMDB API for all languages
  - Cleans and processes the data
  - Calculates weighted scores based on popularity, votes, and ratings
  - Saves processed data to movie_database.csv
  - Uses Prefect for workflow orchestration
  - Can be scheduled to run weekly (configured in the script)

home.py:
  - Main Streamlit dashboard page
  - Displays overview statistics and visualizations
  - Compares foreign language films to English films

utils.py:
  - Helper functions for data loading and processing
  - Caches data for performance (30-second TTL)
  - Handles language and continent mapping
  - Defines brand color palette

genre_map.py:
  - Maps TMDB genre IDs to human-readable genre names
  - Used for genre classification in visualizations

Language.py:
  - Contains language code to language name mappings
  - Groups languages by continent
  - Helper functions for language and continent lookups

pages/­ƒîì_Continent_Dashboard.py:
  - Secondary dashboard page for continent-specific analysis
  - Accessible from the Streamlit sidebar
  - Shows detailed breakdowns by geographic region


WEIGHTED SCORE CALCULATION
---------------------------
The weighted_score is calculated using:
  - 30% normalized popularity
  - 40% normalized vote average (rating out of 10)
  - 30% log-normalized vote count
  - Final score is scaled to 0-100

This scoring system balances popularity, quality, and reliability of ratings.


DATA REFRESH
------------
- The dashboard caches data for 30 seconds (configurable in utils.py)
- To update with fresh data from TMDB, run clean_and_process.py again
- The script can be scheduled to run weekly using Prefect
- Scheduled execution is configured at the bottom of clean_and_process.py


TROUBLESHOOTING
---------------
Issue: "Invalid API key" error
  Solution: Check your .env file and ensure your TMDB API key is correct

Issue: "No module named 'streamlit'" or similar
  Solution: Install required packages using pip install command above

Issue: Dashboard shows no data
  Solution: Make sure you ran clean_and_process.py first to generate 
            movie_database.csv

Issue: API rate limit exceeded
  Solution: Reduce the page_limit variable in clean_and_process.py or wait 
            before making more requests

Issue: Empty or incomplete data
  Solution: Check your internet connection and verify the TMDB API is accessible


CUSTOMIZATION
-------------
- Adjust page_limit in clean_and_process.py to collect more/less data
- Modify BRAND_PALETTE in utils.py to change dashboard colors
- Edit weighted score formula in clean_and_process.py (generate_weighted_score)
- Change cache TTL in utils.py (@st.cache_data decorator)


SECURITY NOTES
--------------
- The .env file contains your API key and is excluded from version control
- Never share your .env file or commit it to Git
- Use .env.example as a template for other users
- The .gitignore file protects sensitive files from being committed

NOTES
-----
- The __MACOSX folder contains Mac system files and can be ignored
- The .idea folder contains IDE configuration files
- pipeline.excalidraw is a visual diagram of the data pipeline
- Data is filtered to include only movies with 50+ votes for reliability


SUPPORT
-------
For TMDB API documentation: https://developers.themoviedb.org/3
For Streamlit documentation: https://docs.streamlit.io
For Prefect documentation: https://docs.prefect.io


================================================================================
Last Updated: February 2026
================================================================================
