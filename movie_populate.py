
import os
import sqlite3
import sys
import csv
import re
import time
from datetime import datetime
from pathlib import Path
from typing import *
from shared import (
    Config,
    ask_user_yes_or_no,
    make_yellow_terminal,make_green_terminal,make_red_terminal  
)
c=Config()



# not in standard library
try:
    from tqdm import tqdm
    from icecream import ic
except: 
    if ask_user_yes_or_no("you want to install libraries with pip"):
        lis_cmd:List[str]=[
            f"{sys.executable} -m pip install tqdm",
            f"{sys.executable} -m pip install icecream",
        ]
        for cmd in lis_cmd:
            if ask_user_yes_or_no(f"you want to execute: '{cmd}' "):
                os.system(cmd)
            
from tqdm import tqdm  
from icecream import ic
    







def _normalize_imdbID(s:str)->int:
    assert isinstance(s,str)
    s=s.replace("tt","")
    s=s.strip()
    return int(s)
    
def _normalize_tmdbID(s:str):
    assert isinstance(s,str)
    s=s.replace("tt","")
    s=s.strip()
    return int(s)




def _movielens_parse_right_parenthasesis(title:str)->int:
    """  'hunger games (2014)':str --> 2014:str  """
    title=title.strip()
    
    s= "__"+title+"__"   # now here we parse year from string
    s = s.split(")")[-2] #
    s = "__"+s           #
    s = s.split("(")[-1] #
    a = s.strip()
 
    return s


def _movielens_remove_year_from_title(title:str)->str:
    """  'hunger games (2014)':str --> 'hunger games':str  """
    title=title.strip()

    
    if not ( (title[-1]==")") and ("(" in title)  ):
        ic(type(title))
        ic(title)
        
    s= title+"__"           # now here we parse title from string
    lis = s.split("(")[:-1] # get before 
    s="".join(lis)
    title = s.strip()
        
    assert not( title=="" )
    
    return title

    
def _movielens_parse_genre(genre:str)->str:
    return genre.strip().lower()


def _is_already_populated(conn)->bool:
    """ get if database is populated"""
    n_movies:int = conn.execute("SELECT COUNT(*) FROM Movie").fetchone()[0]
    
    if n_movies>0:
        return True
    else:
        return False




def get_connection(path_db):
    conn = sqlite3.connect(path_db)
    conn.execute("PRAGMA foreign_keys = ON")
    return conn

def movie_and_genre_information(conn,path_csv) -> None:
    """
    "movieId","title","genres"
    1,"Toy Story (1995)","Adventure|Animation|Children|Comedy|Fantasy"
    2,"Jumanji (1995)","Adventure|Children|Fantasy"
    3,"Grumpier Old Men (1995)","Comedy|Romance"
    4,"Waiting to Exhale (1995)","Comedy|Drama|Romance"
    5,"Father of the Bride Part II (1995)","Comedy"
    6,"Heat (1995)","Action|Crime|Thriller"
    7,"Sabrina (1995)","Comedy|Romance"
    8,"Tom and Huck (1995)","Adventure|Children"
    ...
    
    around 27279 lines
    
    """
    
    assert path_csv==c.path_MOVIELENS_movie
    
    

    inserted_movie_ids: set[int] = set()
    skipped_missing = 0
    skipped_bad_id = 0

    with open(path_csv, "r", encoding="utf-8",
              errors="strict", 
              newline=""
              ) as f:
        csv_reader = csv.reader(f,escapechar="\\") #we need escapechar="\\"
        
        print(f"get from {path_csv}, insert in database")
        print("write: movieId title genres")
        
        #header is "movieId","title","genres"
        header = next(csv_reader) #we skip header
        assert header[0].strip()=="movieId"
        assert header[1].strip()=="title"
        assert header[2].strip()=="genres"
        
        print('"movieId","title","genres" from movielens to:\n  genre table and movie table in database')
        for row in tqdm(csv_reader,desc=f'',total=27_278):
            
            
            row:List
            assert isinstance(row,list)
            assert len(row)==3
            
            raw_movieId,raw_title,raw_genres = row[0],row[1],row[2]
            
            if not( 
                    ("(" in raw_title) and (")" in raw_title) 
                ):
                movieLensMovieId:int = int(raw_movieId.strip())
                title           :str = raw_title.strip()
                releaseYear     :int = c.if_no_year_in_movie_lens_title
            else:
                movieLensMovieId:int = int(raw_movieId.strip())
                title           :str = _movielens_remove_year_from_title(raw_title)
                
                s:str=_movielens_parse_right_parenthasesis(raw_title)
                if s.isnumeric():
                    releaseYear:int = int(s)
                else:
                    releaseYear:int = c.if_no_year_in_movie_lens_title
                    


            assert isinstance(movieLensMovieId,int)
            assert isinstance(title           ,str)
            assert isinstance(releaseYear     ,int)
            
            
            cur = conn.execute(
                """INSERT OR IGNORE INTO MovieLensMovie (movieLensMovieID, title, releaseYear)
                   VALUES (?, ?, ?)""",
                (movieLensMovieId, title, releaseYear),
            )

            inserted_movie_ids.add(movieLensMovieId)

            genres:List[str]
            genres=[]
            if "|" in raw_genres:
                for genre_name in raw_genres.split("|"):
                    genre_name=_movielens_parse_genre(genre_name)
                    genres.append(genre_name)
            else:
                genres.append(_movielens_parse_genre(raw_genres))
            
            assert _movielens_parse_genre(raw_genres)!=""
            
            
            for genre_name in genres:
                conn.execute(
                    "INSERT OR IGNORE INTO Genre " 
                    +" (movieLensMovieId, genreName) VALUES (?, ?)",
                    (movieLensMovieId, genre_name),
                )
            


    print(f"Movies inserted: {len(inserted_movie_ids)}  "
          f"(skipped: missing={skipped_missing}, bad_id={skipped_bad_id})")

def links__tmdbID_and_imdbID(conn,path_csv) -> int:
    """
    "movieId","imdbId","tmdbId"
    1,114709,862
    2,113497,8844
    3,113228,15602
    4,114885,31357
    5,113041,11862
    6,113277,949
    7,114319,11860
    8,112302,45325
    9,114576,9091
    10,113189,710
    11,112346,9087
    12,112896,12110
    13,112453,21032
    ...
    
    around 27279 rows
    """
    assert path_csv==c.path_MOVIELENS_link
    
    updated = 0
    skipp_no_tmdbID = 0
    skipped = 0


    with open(path_csv, "r", encoding="utf-8",
              errors="strict", newline="") as f:
        csv_reader = csv.reader(f)
        
        header = next(csv_reader)
        assert header[0].strip()+header[1].strip()+header[2].strip()=="movieIdimdbIdtmdbId"
        
        for row in tqdm(
                csv_reader,
                desc="reading/writinglinks: movieId imdbId tmdbId",
                total=c.num_expected_movies_with_imdb
                ):
            
            row:List
            assert isinstance(row,list)
            assert len(row)==3
            
            
            
            
            if row==[]:
                skipped+=1
                continue
            
            raw_movieLensMovieID = row[0] 
            raw_imdbID           = row[1]
            raw_tmdbID           = row[2]
            
            
                

            movieLensMovieID:int = int(raw_movieLensMovieID.strip())
            imdbID          :int = _normalize_imdbID(raw_imdbID)
            
            assert isinstance(movieLensMovieID,int)
            assert isinstance(imdbID          ,int)
            
            if raw_tmdbID.strip()=="":
                tmdbID :int = c.if_no_tmdbID

                cur = conn.execute(
                "UPDATE OR IGNORE MovieLensMovie "
                +" SET imdbID = ?, tmdbID = ? WHERE movieLensMovieID = ?",
                    (imdbID, None, movieLensMovieID)
                )    

            else:
                tmdbID :int = _normalize_tmdbID(raw_tmdbID)
                assert isinstance(tmdbID,int)
            
                cur = conn.execute(
                "UPDATE OR IGNORE MovieLensMovie "
                +" SET imdbID = ?, tmdbID = ? WHERE movieLensMovieID = ?",
                    (imdbID, tmdbID, movieLensMovieID)
                )    
                
            updated+=1
            
            
    print(f"Links updated: {updated}  (skipped: {skipped})")
    
    return updated

def ratings(
                    conn,
                    path_csv,
                    n_rating_rows=c.num_expected_rating_rows_in_db
                    )->None:
    f"""
    rating.csv
    "userId","movieId","rating","timestamp"
    1,2,3.5,2005-04-02 23:53:47
    1,29,3.5,2005-04-02 23:31:16
    1,32,3.5,2005-04-02 23:33:39
    1,47,3.5,2005-04-02 23:32:07
    1,50,3.5,2005-04-02 23:29:40
    1,112,3.5,2004-09-10 03:09:00
    1,151,4,2004-09-10 03:08:54
    1,223,4,2005-04-02 23:46:13
    1,253,4,2005-04-02 23:35:40
    1,260,4,2005-04-02 23:33:46
    ...
    
    many lines but we will stop at {n_rating_rows}
    
    """
    
    return
    assert path_csv==c.path_MOVIELENS_rating
    
    
    n_ratings_inserted = 0
    n_no_ratings_insertion = 0
    n_empty_lines = 0
    

    with open(path_csv, newline="", encoding="utf-8", errors="strict") as rating_file:
        reader = csv.reader(rating_file)

        header = next(reader)
        
        s_header:str=header[0].strip()+header[1].strip()+header[2].strip()+header[3].strip()
        assert s_header=="userIdmovieIdratingtimestamp"


        print("reading and writing ratings")
        for row_number, row in tqdm(enumerate(reader, start=1),total=c.num_expected_rating_rows_in_db):
            
            row:List
            assert isinstance(row,list)
            assert len(row)==4
            
            if row_number==n_rating_rows+1:
                break
            
            if row==[]:
                n_empty_lines+=1
                continue  
            
            datasetUserID    :int   = int(row[0].strip())
            movieLensMovieID :int   = int(row[1].strip())
            stars            :float = float(row[2].strip())
            datasetTimestamp :str   = row[3].strip()    
            
            assert isinstance(datasetUserID    ,int   )
            assert isinstance(movieLensMovieID ,int   )
            assert isinstance(stars            ,float )
            assert isinstance(datasetTimestamp ,str   )

            cur = conn.execute(
                """
                INSERT OR IGNORE INTO MovieLensRatingDataset
                (datasetUserID, movieLensMovieID, stars, datasetTimestamp)
                VALUES (?, ?, ?, ?)
                """,
                (datasetUserID,movieLensMovieID,stars,datasetTimestamp)
            )

            # check if there was inserted in database
            if cur.rowcount > 0:
                n_ratings_inserted+= 1
            else:
                n_no_ratings_insertion+= 1

    conn.commit()

    
    print("number of ratings inserted in database",n_ratings_inserted)
    print("number of skipped insertions in database",n_no_ratings_insertion)
    print("number of empty lines in csv",n_empty_lines) 
   
def plot_summaries(conn,path_csv)->None:
    """
        
    [0] id,
    title,
    vote_average,
    vote_count,
    status,
    release_date,
    revenue,
    runtime,
    adult,
    [9] backdrop_path,
    budget,
    homepage,
    imdb_id,
    original_language,
    original_title,
    overview,
    popularity,
    poster_path,
    tagline,
    [19] production_companies,
    production_countries,
    spoken_languages,
    keywords,
    release_year,
    Director,
    AverageRating,
    Poster_Link,
    Certificate,
    IMDB_Rating,
    [29] Meta_score,
    Star1,
    Star2,
    Star3,
    Star4,
    Writer,
    Director_of_Photography,
    Producers,
    Music_Composer,
    genres_list,
    [39] Cast_list,
    overview_sentiment,
    all_combined_keywords
    
    """
    
    
    n_insert = 0
    n_no_insert = 0
    n_empty_lines = 0
    n_no_plotSummary = 0
    n_no_imdb_id = 0
    assert path_csv==c.path_IMDB_PLOTSUMMARIES
    
    
    with open(path_csv, "r", encoding="utf-8",
              errors="replace", newline="") as f:
        
        csv_reader = csv.reader(f)
        
        header = next(csv_reader)
        
        print(f"columns in path:{path_csv}")
        ic(header)

        for i,row in tqdm(enumerate(csv_reader,start=1),desc="2wswss"):
            tot_rows = i

            assert len(row)==42
            
            if row==[]:
                #ic(n_empty_lines,row[12],row[15])    
                n_empty_lines+=1
                continue
            
            
            
            if row[12].strip()=="":
                #ic(n_no_imdb_id,row[12],row[15])
                n_no_imdb_id+=1
                continue
            if row[15].strip()=="":
                #ic(n_no_plotSummary,row[12],row[15])
                n_no_plotSummary+=1


            row:List
            assert isinstance(row,list)
            assert len(row)==42

            
            imdbID      :int = _normalize_imdbID(row[12])
            plotSummary :str = row[15].strip()
            
            assert isinstance(imdbID,int)
            assert isinstance(plotSummary,str)
            
            
            
            #if plotSummary=="":
            #    n_no_plotSummary+=1
            #    continue
            
            
            
            cur = conn.execute(
                "UPDATE MovieLensMovie SET plotSummary = ? WHERE imdbID = ?",
                (plotSummary, imdbID),
            )
            
            if cur.rowcount > 0:
                n_insert+= 1
            else:
                n_no_insert+= 0
                
            
        conn.commit()

    ic(
    n_insert ,
    n_no_insert,
    n_empty_lines ,
    n_no_plotSummary ,
    n_no_imdb_id 
    )
    return None












def print_database_info(conn):
    
    def get_number_of_rows(sql):
        cursor = conn.execute(sql)
        first_row = cursor.fetchone()
        first_column = first_row[0]
        return first_column

    print("--------in database---------")
    print(f"num movies  : {  get_number_of_rows('SELECT COUNT(*) FROM MovieLensMovie')  }")
    print(f"num genres  : {  get_number_of_rows('SELECT COUNT(*) FROM Genre')  }")
    print(f"num movies with imdbID : {  get_number_of_rows('SELECT COUNT(*) FROM MovieLensMovie WHERE imdbID IS NOT NULL     ')  }")
    print(f"num movies with tmdbID : {  get_number_of_rows('SELECT COUNT(*) FROM MovieLensMovie WHERE tmdbID IS NOT NULL     ')  }")
    print(f"num movies with plot   : {  get_number_of_rows('SELECT COUNT(*) FROM MovieLensMovie WHERE plotSummary IS NOT NULL')  }")
    print(f"num users   : {  get_number_of_rows('SELECT COUNT(*) FROM User  ')  }")
    print(f"num ratings : {  get_number_of_rows('SELECT COUNT(*) FROM MovieLensRatingDataset')  }")
    print("----------------------------")
    
    
    