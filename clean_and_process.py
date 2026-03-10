import requests
import pandas as pd
import numpy as np
from prefect import task, flow
import os
from dotenv import load_dotenv, dotenv_values

load_dotenv()

# Input parameters

# page_limit: Set the maximum number of pages to pull data from for each language (20 movies per page)
# Retrieves the API key from a .env file.
page_limit = 1
APIkey = os.getenv("API_KEY")


# Function to check if API is valid, first in format, then by checking a simple url endpoint to validate.
@task
def validate_api_key(APIkey):
    if not APIkey or len(APIkey) != 32:
        raise ValueError("Invalid API key format")
    
    url = f"https://api.themoviedb.org/3/configuration?api_key={APIkey}"
    try:
        response = requests.get(url, timeout=10)
        response.raise_for_status()
        return True
    except requests.exceptions.RequestException as e:
        raise ValueError(f"API key validation failed: {e}")

# Function to make sure page limit is set correctly, and a reasonable number
@task
def validate_page_limit(page_limit):
    if not isinstance(page_limit, int) or page_limit < 1:
        raise ValueError("Page limit must be a positive integer")
    if page_limit > 100:
        raise ValueError("Page limit too high - consider reducing to avoid excessive API calls")
    return page_limit



# Function which takes arguments for original language and page number, and pulls the
# last 20 movies to be added to the database for that langauge having more than 50
# votes for rating.
# Error messages are raised for request timeouts, API limit exceeding, Invalid API codes,
# and other unspecified errors.
@task(retries=5, retry_delay_seconds=2)
def obtain_movie_data(language, page_number, APIkey):
    url = 'https://api.themoviedb.org/3/discover/movie'
    querystring = {
        "api_key": APIkey,
        "page": f"{page_number}",
        "with_original_language": f"{language}",
        "sort_by": "release_date.asc",
        "vote_count.gte": 50
    }
    headers = {"accept": "application/json"}
    
    try:
        response = requests.get(url, headers=headers, params=querystring, timeout=30)
        response.raise_for_status()
        data = response.json()
        
        # Validate response structure
        if 'results' not in data:
            raise ValueError(f"Unexpected API response structure for language {language}, page {page_number}")
            
        return data
        
    except requests.exceptions.Timeout:
        raise Exception(f"Request timeout for language {language}, page {page_number}")
    except requests.exceptions.HTTPError as e:
        if response.status_code == 401:
            raise Exception("Invalid API key")
        elif response.status_code == 429:
            raise Exception("API rate limit exceeded")
        else:
            raise Exception(f"HTTP error {response.status_code}: {e}")
    except requests.exceptions.RequestException as e:
        raise Exception(f"Request failed for language {language}, page {page_number}: {e}")


# Function which retrieves the full genre dictionary from the TMDB database, so that
# genres can be appropriately labelled within the downloaded dataframe
@task(retries=5)
def obtain_genre_list(APIkey):
    url = f"https://api.themoviedb.org/3/genre/movie/list?language=en&api_key="
    full_url = f"{url}{APIkey}"
    
    # Error handling for failed connections, API failure, and genre dictionary having
    # the wrong format.
    try:
        response = requests.get(full_url, timeout=30)
        response.raise_for_status()
        genre_json = response.json()
        
        # Validate response structure
        if 'genres' not in genre_json:
            raise ValueError("Unexpected genre API response structure")
            
        genre_list_df = pd.DataFrame(genre_json['genres'])
        
        if genre_list_df.empty:
            raise ValueError("No genres retrieved from API")
            
        return genre_list_df
        
    except requests.exceptions.Timeout:
        raise Exception("Request timeout for genre list")
    except requests.exceptions.HTTPError as e:
        if response.status_code == 401:
            raise Exception("Invalid API key for genre request")
        else:
            raise Exception(f"HTTP error getting genres: {response.status_code}")
    except requests.exceptions.RequestException as e:
        raise Exception(f"Request failed for genre list: {e}")


# Function to retrieve the full list of languages in the TMDB database, so that these
# can be iterated through when retreiving the movie data.
@task(retries=5)
def obtain_language_list(APIkey):
    url = f"https://api.themoviedb.org/3/configuration/languages?api_key="
    full_url = f"{url}{APIkey}"
    
    # Error handling for failed connections, API failure, and issues with the 
    # format of the language list being retreived
    try:
        response = requests.get(full_url, timeout=30)
        response.raise_for_status()
        language_json = response.json()
        
        if not isinstance(language_json, list):
            raise ValueError("Unexpected language API response structure")
            
        language_list = [l["iso_639_1"] for l in language_json if "iso_639_1" in l and l["iso_639_1"]]
        
        if not language_list:
            raise ValueError("No languages retrieved from API")
            
        return language_list
        
    except requests.exceptions.Timeout:
        raise Exception("Request timeout for language list")
    except requests.exceptions.HTTPError as e:
        if response.status_code == 401:
            raise Exception("Invalid API key for language request")
        else:
            raise Exception(f"HTTP error getting languages: {response.status_code}")
    except requests.exceptions.RequestException as e:
        raise Exception(f"Request failed for language list: {e}")


# Function which takes the full language list previously retrieved, and iterates through
# all languages and each page number between 1 and the previously defined page limit. First an empty 
# main dataframe with the required column headings is generated. Then, for each language and page_number,
# the'obtain_movie_data' function is called, and a page of 20 films is obtained, converted into a dataframe,
# and joined to the bottom of the main dataframe. The complete dataframe is output from the function.
@task
def create_dataframe(page_limit, language_list, APIkey):
    if not language_list:
        raise ValueError("Language list is empty")
    
    all_languages_df = pd.DataFrame(columns=['adult', 'backdrop_path', 'genre_ids', 'id', 'original_language',
        'original_title', 'overview', 'popularity', 'poster_path',
        'release_date', 'title', 'video', 'vote_average', 'vote_count'])
    
    total_requests = len(language_list) * page_limit
    current_request = 0
    
    for language in language_list:
        for page_number in range(1, page_limit+1):
            current_request += 1
            try:
                movie_data = obtain_movie_data(language, page_number, APIkey)
                if movie_data and 'results' in movie_data and movie_data['results']:
                    language_df = pd.DataFrame(movie_data['results'])
                    all_languages_df = pd.concat([all_languages_df, language_df], ignore_index=True)
                    print(f"Progress: {current_request}/{total_requests} - Got {len(movie_data['results'])} movies for {language}, page {page_number}")
                else:
                    print(f"No results for language {language}, page {page_number}")
            except Exception as e:
                print(f"Failed to get data for language {language}, page {page_number}: {e}")
                continue
    # Error handling for no data output, empty pages returned by the function.
    if all_languages_df.empty:
        raise ValueError("No movie data retrieved from any language/page combination")
    
    print(f"Retrieved {len(all_languages_df)} total movie records")
    return all_languages_df



# Function to clean the dataframe. Removes duplicates, drops rows with NA values for all columns 
# subsequently needed for calculation and metrics, i.e. popularity, vote average and vote count.
# Sanity checks included to flag for issues such as cleaning removing all data from df, and logging
# number of duplicates and NA rows removed.
@task
def clean_df(all_languages_df):
    """Clean dataframe with error handling"""
    if all_languages_df.empty:
        raise ValueError("Cannot clean empty dataframe")
    
    initial_count = len(all_languages_df)
   
    all_languages_df.drop_duplicates(subset=["id"], inplace=True)
    duplicate_count = initial_count - len(all_languages_df)
    
    all_languages_df.dropna(subset=["popularity", "vote_average", "vote_count"], inplace=True)
    na_count = initial_count - duplicate_count - len(all_languages_df)
    
    if len(all_languages_df) == 0:
        raise ValueError("No valid data remaining after cleaning")
    
    all_languages_df.set_index("id", inplace=True)
    
    # Fix the column drop (missing inplace=True)
    all_languages_df.drop(columns=['backdrop_path'], inplace=True, errors='ignore')
    
    print(f"Cleaned data: removed {duplicate_count} duplicates, {na_count} rows with missing values")
    print(f"Final dataset: {len(all_languages_df)} movies")
    return all_languages_df


# Function for correcting all data types to appropriate values. Release date is stored as datetime,
# vote_count as an integer, and adult is stored as a boolean.
@task
def set_data_types(all_languages_df):
    """Setting correct data types with error handling"""
    if all_languages_df.empty:
        raise ValueError("Cannot set data types on empty dataframe")
    
    try:
        all_languages_df['release_date'] = pd.to_datetime(all_languages_df['release_date'], errors='coerce')
        all_languages_df['vote_count'] = all_languages_df['vote_count'].astype(int)
        all_languages_df['adult'] = all_languages_df['adult'].astype(bool)
        
        # Error handling for issues with data type conversions; if movies with invalid dates are 
        # processed a warning is shown. 
        invalid_dates = all_languages_df['release_date'].isna().sum()
        if invalid_dates > 0:
            print(f"Warning: {invalid_dates} movies have invalid release dates")
            
        return all_languages_df
        
    except Exception as e:
        raise ValueError(f"Failed to set data types: {e}")


# The dataframe made from the input list of all genres is used to turn lists of genre IDs into lists
# of genre names. A new column is added to the film dataframe with these lists of genre names.
@task
def create_genre_names(all_languages_df, genre_list_df):
    """Create genre names with error handling"""
    if genre_list_df.empty:
        raise ValueError("Genre list is empty")
    
    if all_languages_df.empty:
        raise ValueError("Movie dataframe is empty")
    
    def safe_genre_lookup(genre_ids):
        try:
            if not isinstance(genre_ids, list):
                return []
            return [
                genre_list_df.iloc[genre_list_df[genre_list_df['id']==d].index[0]]['name'] 
                for d in genre_ids if d in genre_list_df['id'].values
            ]
        except (IndexError, KeyError):
            return []  # Return empty list if lookup fails
    
    all_languages_df['genre_names'] = all_languages_df['genre_ids'].apply(safe_genre_lookup)
    
    # Check how many movies got genre names
    movies_with_genres = (all_languages_df['genre_names'].apply(len) > 0).sum()
    print(f"Successfully mapped genres for {movies_with_genres}/{len(all_languages_df)} movies")
    
    return all_languages_df


# Function to calculate weighted score for movie rating, where the popularity scores are 
# weighted by the log of the vote counts for each movie. The returned number is a value between 
# 0 and 100, with 100 being the highest.
@task
def generate_weighted_score(all_languages_df):
    """Exploit score calculator with error handling"""
    if all_languages_df.empty:
        raise ValueError("Cannot generate scores for empty dataframe")
    
    # Check for required columns
    required_cols = ["popularity", "vote_average", "vote_count"]
    missing_cols = [col for col in required_cols if col not in all_languages_df.columns]
    if missing_cols:
        raise ValueError(f"Missing required columns: {missing_cols}")
    
    try:
        # Exploit score calculator
        pop_min, pop_max = all_languages_df["popularity"].min(), all_languages_df["popularity"].max()
        
        # Handle edge case where all popularity values are the same
        if pop_max == pop_min:
            all_languages_df["pop_norm"] = 0.5  # Set to middle value
        else:
            all_languages_df["pop_norm"] = (all_languages_df["popularity"] - pop_min) / (pop_max - pop_min)
        
        all_languages_df["vote_avg_norm"] = all_languages_df["vote_average"] / 10
            
        # Use log normalization for vote count
        max_log_vote = np.log1p(all_languages_df["vote_count"]).max()
        if max_log_vote == 0:
            all_languages_df["vote_cnt_norm"] = 0
        else:
            all_languages_df["vote_cnt_norm"] = np.log1p(all_languages_df["vote_count"]) / max_log_vote
        
        all_languages_df["weighted_score"] = (
            0.3 * all_languages_df["pop_norm"] +
            0.4 * all_languages_df["vote_avg_norm"] +
            0.3 * all_languages_df["vote_cnt_norm"]
        ) * 100
        all_languages_df["weighted_score"] = all_languages_df["weighted_score"].round(2)
        
        print(f"Generated weighted scores - Range: {all_languages_df['weighted_score'].min():.2f} to {all_languages_df['weighted_score'].max():.2f}")
        return all_languages_df
        
    except Exception as e:
        raise ValueError(f"Failed to generate exploit scores: {e}")



# Function to save the cleaned film dataframe to a csv file. Error handling included for
# permission errors or save errors.
@task
def save_to_csv(df, filename="movie_database.csv"):
    """Save dataframe to CSV with error handling"""
    try:
        df.to_csv(filename)
        print(f"Successfully saved {len(df)} records to {filename}")
    except PermissionError:
        raise Exception(f"Permission denied: Cannot write to {filename}")
    except Exception as e:
        raise Exception(f"Failed to save CSV file: {e}")


# Function to run flow from data collection through cleaning to saving the csv. Validation steps 
# included at key intervals to provide feedback on data collection.
@flow
def run_pipeline():
    try:
        print("Starting movie data pipeline...")
        
        # Validate inputs first
        validate_api_key(APIkey)
        validate_page_limit(page_limit)
        print("✓ API key and parameters validated")
        
        # Get reference data
        genre_list_df = obtain_genre_list(APIkey)
        language_list = obtain_language_list(APIkey)
        
        if not language_list:
            raise ValueError("No languages retrieved from API")
        
        print(f"✓ Retrieved {len(genre_list_df)} genres and {len(language_list)} languages")
        print(f"Processing {len(language_list)} languages with {page_limit} pages each")
        
        # Process movie data
        movie_df = create_dataframe(page_limit, language_list, APIkey)
        cleaned_movie_df = set_data_types(clean_df(movie_df))
        cleaned_with_g_names = create_genre_names(cleaned_movie_df, genre_list_df)
        completed_df = generate_weighted_score(cleaned_with_g_names)
        
        # Save results
        save_to_csv(completed_df)
        print(f"✓ Pipeline completed successfully with {len(completed_df)} movies")
        print("\nSample of final data:")
        print(completed_df.head())
        
        return completed_df
        
    except Exception as e:
        print(f"❌ Pipeline failed: {e}")
        raise


# Runs the program from a server at scheduled intervals
if __name__ == "__main__":
    run_pipeline.serve(name="film_data_scrape", cron="0 0 * * MON")

