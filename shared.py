from dataclasses import dataclass
from pathlib import Path


#####def display_image(path_image,title=""):
#####    root = tk.Tk()
#####    root.title(title)
#####    image = tk.PhotoImage(file=path_image)
#####    label = tk.Label(root, image=image)
#####    label.pack()
#####    root.mainloop()


def make_green_terminal(text:str)->str:
    return f"\033[32m{text}\033[0m"

def make_yellow_terminal(text:str)->str:
    return f"\033[33m{text}\033[0m"

def make_red_terminal(text:str)->str:
    return f"\033[41m{text}\033[0m"

def ask_user_yes_or_no(text):
    while True:
        try:
            print(f"{text}??? [y/n]")
            inp = input(">").strip().lower()
            if inp=="y":
                return True
            if inp=="n":
                return False
        except:
            s:str=make_red_terminal(f"\nnot valid input:{inp}\n")
            print(s)












@dataclass(frozen=True)
class Config:
    
    path_testing_and_analyze_folder :Path = Path(r"testing_and_analyse")
    path_embeddings_result_folder   :Path = Path(r"embeddings")
    path_MOVIELENS_folder           :Path = Path(r"data/MOVIELENS")
    path_IMDB_PLOTSUMMARIES_folder  :Path = Path(r"data/IMDB_TMDB_PLOT_SUMMARIES")

    #scripts
    path_server_script         :Path = Path(r"server.py")
    path_setup_script          :Path = Path(r"server.py")
    path_movie_populate_script :Path = Path(r"movie_populate.py")
    
    path_analyse_plotsummaries_dataset_script :Path = Path(r"testing_and_analyse\view_rows__IMDB_TMDB_MOVIES_CSV.py")
    
    path_CMU_characters_metadata :Path = Path(r"data/CMU/character.metadata.tsv") #dessa används inte , kanske de används senare      
    path_CMU_movie_metadata      :Path = Path(r"data/CMU/movie.metadata.tsv")     #dessa används inte , kanske de används senare  
    path_CMU_Name_clusters       :Path = Path(r"data/CMU/name.clusters.txt")      #dessa används inte , kanske de används senare 
    path_CMU_plot_summaries      :Path = Path(r"data/CMU/plot_summaries.txt")     #dessa används inte , kanske de används senare  
    path_CMU_tvtropes_clusters   :Path = Path(r"data/CMU/tvtropes.clusters.txt")  #dessa används inte , kanske de används senare     
    
    
    path_MOVIELENS_genome_score  :Path = Path(r"data/MOVIELENS/genome_scores.csv")
    path_MOVIELENS_genome_tags   :Path = Path(r"data/MOVIELENS/genome_tags.csv")
    path_MOVIELENS_link          :Path = Path(r"data/MOVIELENS/link.csv")
    path_MOVIELENS_movie         :Path = Path(r"data/MOVIELENS/movie.csv")
    path_MOVIELENS_rating        :Path = Path(r"data/MOVIELENS/rating.csv")
    path_MOVIELENS_tag           :Path = Path(r"data/MOVIELENS/tag.csv")
    
    path_IMDB_PLOTSUMMARIES       :Path = Path(r"data\IMDB_TMDB_PLOT_SUMMARIES\IMDB TMDB Movie Metadata Big Dataset (1M).csv")

    path_main_db    :Path = Path(r"main.db")

    path_embeddings                :Path = Path(r"embeddings/embeddings.npy")
    path_embeddings_movieids       :Path = Path(r"embeddings/embeddings_movieids.npy")
    path_embeddings_extra_metadata :Path = Path(r"embeddings/embeddings_extra_metadata.json")
    embedding_model_name = "BAAI/bge-small-en-v1.5"  #möjligtvis ändra denna

    num_expected_rows_in__movie_metadata_1M :int = 1_072_257
    num_expected_rating_rows_in_db    :int = 5_000_000 # we stop here we dont need more
    num_expected_plot_summaries_in_db :int = 27_278
    num_expected_movies_with_imdb     :int = 27_278
    
    if_no_year_in_movie_lens_title :int = 1000
    if_no_tmdbID :int = 123456789123456789
    
    
    min_rating = 0
    max_rating = 5 # is in description
    
    all_movielens_genres =( 
        "action"     ,
        "adventure"  ,
        "animation"  ,
        "children"   ,
        "comedy"     ,
        "crime"      ,
        "documentary",
        "drama"      ,
        "fantasy"    ,
        "film-noir"  ,
        "horror"     ,
        "imax"       ,
        "musical"    ,
        "mystery"    ,
        "romance"    ,
        "sci-fi"     ,
        "thriller"   ,
        "war"        ,
        "western"    ,
    )
    
    
    
    
    
    
    schema_db = """

PRAGMA foreign_keys = ON;


CREATE TABLE IF NOT EXISTS User (
    userID         TEXT PRIMARY KEY,
    email          TEXT NOT NULL UNIQUE,
    passwordHash   TEXT NOT NULL,
    
    role           TEXT NOT NULL CHECK (role IN ( 'viewer','curator','analyst' )),
    departmentName TEXT,  -- Curator   maybe we edit this to both have these two attributes
    employeeId     TEXT   -- DataAnalyst 
);


CREATE TABLE IF NOT EXISTS MovieLensMovie (
    movieLensMovieID     INTEGER PRIMARY KEY,
    imdbID      INTEGER UNIQUE,
    tmdbID      INTEGER UNIQUE,
    title       TEXT NOT NULL,
    plotSummary TEXT,
    releaseYear INTEGER
);

CREATE TABLE IF NOT EXISTS Genre (
    genreID            INTEGER PRIMARY KEY,
    movieLensMovieID   INTEGER NOT NULL,
    genreName          TEXT NOT NULL,
    
    UNIQUE(movieLensMovieID, genreName),
    FOREIGN KEY (movieLensMovieID) 
        REFERENCES MovieLensMovie(movieLensMovieID) 
        ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS MovieCast (       
    castID        INTEGER PRIMARY KEY,
    movieLensMovieID       INTEGER NOT NULL,
    actorName     TEXT NOT NULL,
    characterName TEXT,
    actorGender   TEXT CHECK (actorGender IN ( 'M','F' )),            --  OR actorGender IS NULL),  testar detta
    actorAge      INTEGER NOT NULL,
    actorDOB      TEXT NOT NULL,
    
    UNIQUE(movieLensMovieID, actorName, characterName),
    FOREIGN KEY (movieLensMovieID) 
        REFERENCES MovieLensMovie(movieLensMovieID) 
        ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS MovieLensRatingDataset (
    datasetRatingID   INTEGER PRIMARY KEY,   -- here is an meaningless unique id for each row
    datasetUserID     INTEGER NOT NULL,      -- userid for entries in dataset
    movieLensMovieID  INTEGER NOT NULL,        -- same as in the movie data we have stored
    stars             REAL  NOT NULL CHECK (stars BETWEEN 0.99 AND 5.01), -- rating for the entry
    datasetTimestamp  TEXT NOT NULL,        -- timestamps for the rows in dataset file
    
    UNIQUE (datasetUserID, movieLensMovieID),
    
    FOREIGN KEY (movieLensMovieID) 
        REFERENCES MovieLensMovie(movieLensMovieID) 
        ON DELETE CASCADE
);




CREATE INDEX IF NOT EXISTS idx_movie_title   
ON MovieLensMovie(title);

CREATE INDEX IF NOT EXISTS idx_movie_year     
ON MovieLensMovie(releaseYear);

CREATE INDEX IF NOT EXISTS idx_genre_name     
ON Genre(genreName);

CREATE INDEX IF NOT EXISTS idx_rating_movie
ON MovieLensRatingDataset(movieLensMovieID);

CREATE INDEX IF NOT EXISTS idx_rating_user    
ON MovieLensRatingDataset(datasetUserID);


"""
    
    
    
    
    
    
    
    
    
    
    
    
    
    