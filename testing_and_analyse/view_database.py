import sys
import os

#==== goto project root ======================
""" 
We would need to include this codeblock on files not in project root


We run this block to go to project root.

Then we can run file like normally like its in project root.

If we do not do this we can not load shared.py.
 and will also not be able to access the dataset files or database.
 
TODO find better solution if it exist, 
 else we can paste this on each python file that is child to script root
"""
def goto_project_root():
    project_root_abs_path = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
    if project_root_abs_path not in sys.path: 
        sys.path.insert(0, project_root_abs_path)  
    os.chdir(project_root_abs_path)      
goto_project_root()
#============================================









import sqlite3
import os
import csv
import sys
import re
import time
from pathlib import Path
from datetime import datetime
from typing import List,Tuple,Dict,Callable
import tkinter as tk
import webbrowser

import movie_populate
from shared import (
    Config,
    ask_user_yes_or_no,
    make_yellow_terminal,make_green_terminal,make_red_terminal
)
c = Config()



#===== install packages if not installed ==========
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
#===================================================




def get_connection(path_db):
    conn = sqlite3.connect(path_db)
    conn.execute("PRAGMA foreign_keys = ON")
    return conn







def display_from_database(genre:str="", id_A:int=1, id_B:int=1000):

    out_lis_movieLensMovieID=[]    

    with get_connection(c.path_main_db) as conn:
        cur = conn.cursor()

        print(make_yellow_terminal(f"\n ----   get MovieLensMovieID {id_A} to {id_B}  ----"))

        cur.execute(
            "SELECT movieLensMovieID, imdbID, tmdbID, title, plotSummary, releaseYear "
            "FROM MovieLensMovie WHERE movieLensMovieID BETWEEN ? AND ? "
            "ORDER BY movieLensMovieID",
            (id_A,id_B),
        )
        rows = cur.fetchall()
        
        #                       {..., id:fullrow,...}
        retrived_movies_by_id = {row[0]:row for row in rows}


        for id in range(id_A,id_B+1):
            
            if id not in retrived_movies_by_id:
                print(make_red_terminal(f"\n[movie {id} not found]"))
                continue
            
            
            row = retrived_movies_by_id[id]
            
            movieLensMovieID,imdbID,tmdbID,title,plotSummary,releaseYear = row

            cur.execute(
                "SELECT genreName FROM Genre WHERE movieLensMovieID = ? ORDER BY genreName",
                (id,),
            )
            genre_rows = cur.fetchall()
            retrived_genres = [genre_row[0] for genre_row in genre_rows]

            # filter if genre not incluted
            if ( genre!="" )and( genre not in retrived_genres ):
                continue

            
            out_lis_movieLensMovieID.append(movieLensMovieID)
            
            print(make_green_terminal("\n-------------------------------------------"))
            print(make_green_terminal(f"--- MovieLensMovieID={movieLensMovieID} ---"))
            print(f"movie title       : {title}")
            print(f"movie releaseYear : {releaseYear}")
            print(f"movie imdbID      : {imdbID}")
            print(f"movie tmdbID      : {tmdbID}")
            print(f"movie plotSummary : {make_yellow_terminal(plotSummary)}")
            print(f"movie genres      : {', '.join(retrived_genres) or '-'}")


    








def get_all_genres() -> list[str]:
    
    with get_connection(c.path_main_db) as conn:
        rows = conn.execute(
            "SELECT DISTINCT genreName FROM Genre"
        ).fetchall()
    genres=[ row[0] for row in rows]
    return genres



if __name__ == "__main__":
    
    genres = get_all_genres()
    ic(genres)
    
    horror_movies:List[int] = display_from_database(genre="horror", id_A=1,id_B=500)
    ic(horror_movies)