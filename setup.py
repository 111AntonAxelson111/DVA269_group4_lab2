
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
from shared import Config,ask_user_yes_or_no,make_yellow_terminal,make_green_terminal,make_red_terminal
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


ic(c.path_embeddings_result_folder)
#==== function to print message and time ==========
# this is not really important
_time_start = time.time()
_time_last  = time.time()
def print_time(s:str|None= None):
    try:
        global _time_start, _time_last
        now = time.time()
        print("| ")
        print("| ",s)
        print(f"| Time diff A: {make_yellow_terminal(str(round(now - _time_start)))}")
        print(f"| Time diff B: {make_yellow_terminal(str(round(now - _time_last)))}")
        print("| ")
        _time_last = now
    except Exception:
        pass
#===================================================





def handle_dataset_paths()->None:
    


    def open_url(url):
        webbrowser.open(url)


    plotsummary_paths= [
    c.path_MOVIELENS_folder       ,
    c.path_MOVIELENS_genome_score ,
    c.path_MOVIELENS_genome_tags  ,
    c.path_MOVIELENS_link         ,
    c.path_MOVIELENS_movie        ,
    c.path_MOVIELENS_rating       ,
    c.path_MOVIELENS_tag          
    ]

    for path in plotsummary_paths:
        
        if not(path.exists() or path.is_file()):
            print("file is missing, you need to download it.")
            print("path:",path)
            print("read the README.md and download the files correctly")
            
            if ask_user_yes_or_no("Do you want to open the url of download page in browser"):
                open_url(r"https://www.kaggle.com/datasets/grouplens/movielens-20m-dataset")
            print()
            print("now to execute setup.py successfully you need to download the dataset files first")
            print("press enter to exit")
            input(">")
            sys.exit()
            
    plotsummary_paths= [c.path_IMDB_PLOTSUMMARIES]
    
    for path in plotsummary_paths:
        
        if not(path.exists() or path.is_file()):
            print("file is missing, you need to download it.")
            print("path:",path)
            print("read the README.md and download the files correctly")
            
            if ask_user_yes_or_no("Do you want to open the url of download page in browser"):
                open_url(r"https://www.kaggle.com/datasets/shubhamchandra235/imdb-and-tmdb-movie-metadata-big-dataset-1m/data")
            print()
            print("now to execute setup.py successfully you need to download the dataset files first")
            print("press enter to exit")
            input(">")
            sys.exit()
            



def get_connection(path_db):
    conn = sqlite3.connect(path_db)
    conn.execute("PRAGMA foreign_keys = ON")
    return conn

def handle_database():
    """
    """
    path_db = c.path_main_db
    
    

    #
    # check if database already exist
    # user can select to remove the database if they want to redo it from scratch.
    #
    # check if database already exist
    if ( path_db.exists() or path_db.is_file()):
        
        # ask user if they want to delete database 
        if ask_user_yes_or_no(f"you want to remove file {path_db} "):
            if ask_user_yes_or_no(f"are you really sure you want to delete {path_db} "):
                
                c.path_main_db.unlink() # we delete database
                time.sleep(3)
    

    #if database not exist then create it and populate it
    if not( path_db.exists() or path_db.is_file()):
        
        
        # create database with schema from config file
        print_time(" initiate database with the schema ")
        with get_connection(path_db) as conn:
                conn.executescript(c.schema_db)
        conn.close()
        print(f"Database initialized at {path_db}")
        


        with get_connection(path_db) as conn:

            # write titles and year to Movie table
            # write genreNames and movies to Genre table
            print_time("1")
            ic(c.path_MOVIELENS_movie)
            movie_populate.movie_and_genre_information(conn,c.path_MOVIELENS_movie)            
            
            # write imdbID,tmdbID to database
            print_time("2")
            ic(c.path_MOVIELENS_link)
            movie_populate.links__tmdbID_and_imdbID(conn,c.path_MOVIELENS_link)

            # write ratings to database
            print_time("3")
            ic(c.path_MOVIELENS_rating)
            movie_populate.ratings(conn,c.path_MOVIELENS_rating)

            #write plot summaries to database
            print_time("4")
            ic(c.path_IMDB_PLOTSUMMARIES)
            movie_populate.plot_summaries(conn,c.path_IMDB_PLOTSUMMARIES)
            
            # now we are done with populating the database
            # now we display how the database is
            print_time("5")
            movie_populate.print_database_info(conn)
            
    conn.close()
    print("Populate complete.")    



def setup():
    
    #
    # Here we create folders
    #
    folders:List[Path]=[
        c.path_embeddings_result_folder,
        c.path_MOVIELENS_folder,
        c.path_IMDB_PLOTSUMMARIES_folder,
        c.path_testing_and_analyze_folder
    ]
    for folder in folders: #if not folder exist create it
        folder.mkdir(parents=True, exist_ok=True) 
        if not folder.is_dir: 
            raise ValueError("somthing wrong with not folders being created {folder} was supposed to be an folder")
    
    
    #
    # Make sure datsets exist before moving forward
    # help download if not exist
    #
    handle_dataset_paths()
    
    
    # check all the script paths exist
    if not( 
           #script we use to run the system we initiate here
           #c.path_server_script.exists()        skip this now
           #or c.path_server_script.is_file()    skip this now
           
           #script we use to write movie data in the database
           c.path_movie_populate_script.exists()
           or c.path_movie_populate_script.is_file()
           
           # script we use to create the embeddings
           #or path_create_embeddings_script.exists()    skip this now
           #or path_create_embeddings_script.is_file()   skip this now
           ):
        raise ValueError()


    # this creates and populates the database
    # before it makes sure system is corect.
    handle_database()
    
    """ we do this later
    
    
    # create embeddings if user say yes and they already do not exist
    if ask_user_yes_or_no("do you want to continue and create embeddings"):
            
        # we create the embeddings
        if not(
            path_embeddings.exists() 
            or path_embeddings_metadata.exists()  # array of embedded movie plotssummaries
            or path_embeddings_movie_ids.exists() # array of movie ids
            or path_embeddings_metadata.exists()  # json file that contain extra info
            ):
            create_embeddings()  
        else:
            print("embeddings already exist")
            print("there was no embeddings that was created")
    
    """






if __name__ == "__main__":
    setup()