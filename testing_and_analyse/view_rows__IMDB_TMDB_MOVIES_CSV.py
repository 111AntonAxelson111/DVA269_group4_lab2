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








from pathlib import Path
import csv
from typing import *
from shared import (
    Config,
    make_green_terminal,make_yellow_terminal,ask_user_yes_or_no
)

c = Config()


#===== install packages if not installed ==========
# not in standard library
try:
    import numpy as np
except: 
    if ask_user_yes_or_no("you want to install libraries with pip"):
        lis_cmd:List[str]=[
            f"{sys.executable} -m pip install numpy",
        ]
        for cmd in lis_cmd:
            if ask_user_yes_or_no(f"you want to execute: '{cmd}' "):
                os.system(cmd)
import numpy as np
#===================================================





def select_rows()->Tuple[int,int]:
    a=int(input("write start row number >"))
    b=int(input("write end   row number >"))
    return (a,b)
    
def get_rows_from_csv(start_row:int, 
            end_row  :int, 
            path_csv :Path  ) -> List[List[str]]:
    
    rows: List[List[str]]
    rows=[]
    
    with open(path_csv, "r", encoding="utf-8", newline="") as f:
        reader = csv.reader(f)
        for i, row in enumerate(reader):
            if i < start_row:
                continue
            if i >= end_row:
                break
            rows.append(row)
            
    return rows

def display_selected_rows(a: int, b: int) -> None:
    header_rows = get_rows_from_csv(0, 1, c.path_IMDB_PLOTSUMMARIES)
    assert len(header_rows) == 1
    header:List[str] = header_rows[0]

    enum_header:List[str] = [
        "___"+str(i)+"__" 
        for i,_ in enumerate(header,start=1)
    ]

    selected_rows: List[List[str]] = get_rows_from_csv(a,b+1, c.path_IMDB_PLOTSUMMARIES)
    rows: np.ndarray = np.array(selected_rows, dtype=object)

    title_col:np.ndarray = rows[:, 1] 
    assert len(title_col)== b-a +1

    n_rows, n_cols = rows.shape
    for r_i in range(n_rows):

        movie_title:str = title_col[r_i]
        movie_title:str = "\n\n=================== " + str(movie_title) + " ================="
        movie_title:str = make_green_terminal(movie_title)
        print(movie_title)
        print()


        for c_i in range(n_cols):
            
            s_enum_header = enum_header[c_i]
            s_header = header[c_i] if len(header[c_i])>8 else str(header[c_i]+"        ")[0:9]
            s  = ""
            s += make_green_terminal(s_enum_header) + "\t"
            s += make_yellow_terminal(s_header) + "\t"
            s += " : "
            s += str(rows[r_i, c_i])
            print(s)
            
        



def main():
    
    a,b=select_rows()
    display_selected_rows(a,b)
    
if __name__=="__main__":
    main()