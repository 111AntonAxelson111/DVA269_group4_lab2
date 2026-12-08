import sqlite3
from icecream import ic
import numpy as np
from typing import List,Tuple,Dict
from dataclasses import dataclass
from shared import Config
c=Config()


@dataclass
class Movie:
    id :int  #movielens id we use
    genres: List[str]
    title: str

@dataclass
class UserData:
    watchlist      :List[Movie]
    ratings        :List[Tuple[Movie,int]]
    favorite_genres:List[str]




def get_genres_from_mid(mid) -> List[str]:
    
    out_genres:List[str] = []

    with get_connection(c.path_main_db) as conn:
        rows = conn.execute(
            "SELECT genreName FROM Genre "
            "WHERE movieLensMovieID = ? ORDER BY genreName",
            (mid,),
        ).fetchall()

    out_genres =  [row[0] for row in rows]
    return out_genres

def get_title_from_mid(mid) -> str:
    
    with get_connection(c.path_main_db) as conn:
        row = conn.execute(
            "SELECT title FROM MovieLensMovie "
            "WHERE movieLensMovieID = ?",
            (mid,),
        ).fetchone()
    
    out_title = row[0]
    assert out_title!=""
    
    return out_title

def get_connection(path_db):
    conn = sqlite3.connect(path_db)
    conn.execute("PRAGMA foreign_keys = ON")
    return conn

def fetch_movies(n) -> list[Movie]:
    """
    from database get n first movies
    """
    with get_connection(c.path_main_db) as conn:
        rows = conn.execute(
            "SELECT m.movieLensMovieID, m.title "
            "FROM MovieLensMovie m "
            "JOIN Genre g ON g.movieLensMovieID = m.movieLensMovieID "
            "WHERE g.genreName != '(no genres listed)' "
            "GROUP BY m.movieLensMovieID "
            "ORDER BY m.movieLensMovieID "
            "LIMIT ?",
            (n,),
        ).fetchall()

        # Here is the movie ids we got
        lis_movie_ids = [row[0] for row in rows]
        
        # Here we store movie id with its genre
        mappings__id_genres = {
            id: [] 
            for id in lis_movie_ids
        }
        mappings__id_genres: dict[int,list[str]]
        
        # Here we get the genres for the movie ids
        s= "?"*len(lis_movie_ids)
        q = ",".join(s)
        for id, genres in conn.execute(
                f"SELECT movieLensMovieID, genreName FROM Genre "
                f"WHERE movieLensMovieID IN ({q}) ORDER BY genreName",
                lis_movie_ids 
                ):
            mappings__id_genres[id].append(genres)
            
    #Now we have movie ids mapped to its genres
    
    
    out_movies:List[Movie] = [
        Movie(
            id=mid, 
            title=title, 
            genres=tuple(mappings__id_genres[mid])
            )
        for mid, title in rows
    ]
    
    assert len(out_movies)==n
    
    return out_movies

def recommend_sort(
    userdata  :UserData,
    inp_movies:List[Movies],
    scaling   :Tuple[float,float,float]
    )->List[Movie]:
    """
    input is user data and selected movies
    based on user data we sort movies based 
    on how recommended it should be for user
    
    
    
    
    How we do this is that we try doing it by using 
    numpy arrays and have position in array be the 
    movielens genres.
    
    Movielens genres will be central for all how 
    the recommendations will happen.
    
    What we do is we for the userdata we first get 
    an array for each of the 3 userdata fields. 
    From each of these we compute an vector with 
    values between 0 and 1.
    
    Then based on these 3 vectors we will scale 
    them and combine them into an final vector.
    
    This final vector will be used to evaluate
    how recommended movie should be.
    
    """
    
    
    def get_recommendations_arr__more_advanced(
        userdata:UserData,
        genre_arr:np.ndarray,
        scaling:Tuple[float,float,float]
        ):

        #this is output array
        recommend_genre_arr = np.zeros_like(genre_arr)
        N = len(recommend_genre_arr)
        
        scaling__favorite_genres = scaling[0] #0.6
        scaling__ratings         = scaling[1] #1.2
        scaling__watchlist       = scaling[2] #1.0
        assert scaling__favorite_genres >= 0
        assert scaling__ratings         >= 0
        assert scaling__watchlist       >= 0
        
        ######### we dont use now
        ####total_scaling = (
        ####    scaling__favorite_genres
        ####    +scaling__ratings
        ####    +scaling__watchlist
        ####)
        
        #
        # Scaling should be positive.
        # Scaling here should be such where each 
        #  are just how much influence each of 
        #  these should have.
        #
        # output:
        #   arr1*scaling__favorite_genres  
        #   + arr2*scaling__ratings  
        #   + arr3*scaling__watchlist
        #    
        
        
        
        ############# 1.  favorite genres --> arr
        #
        # We assign values of 1 or 0 to each genre.
        # We assign genre in arr1 with 1 if genre
        #  is in user selected favorite genres.
        # We assign 0 if not in favorite genres.
        # 
        # #
        
        #output
        arr1 = np.zeros_like( 
            genre_arr,
            dtype=np.float64
            ) 
        assert isinstance(userdata,UserData)
        user_genres:List[str] = userdata.favorite_genres
        
        for i,genre in enumerate(genre_arr):
            for user_genre in user_genres:
                if genre==user_genre:
                    arr1[i]=1
                    
        for a in arr1:
            assert 0<=a<=1
        #############
        
        

        
        ############# 2. user ratings --> arr
        #
        # This gives values for each genre. 
        # It is based on ratings for movies.
        #
        # Values are based on the scores in
        #  user ratings.
        # Values are also adjusted for how many 
        #  items for each genre
        #
        # average rating --> 0.5
        # max rating --> 1
        # min rating --> 0
        # 
        ##
        
        #output
        arr2 = np.zeros_like(
            genre_arr,
            dtype=np.float64
            ) 
    
        
        #have flattend list of genre,score  #we get it from ratings
        lis__genre_score=[]
        for movie,score in userdata.ratings:    
            for genre in movie.genres:
                lis__genre_score.append((genre,score))
        
        #--------------kind of same in part1 and part2 ------
        #add to arr2 here with sum score for each genre
        for genre,score in lis__genre_score:
            idx= mappings__genre_idx[genre]
            arr2[idx]+= score

        # we divide each item with max value of array
        max_val = arr2.max()
        arr2= arr2/max_val
        
        
        # then we make sure everything within 0 to 1
        for a in arr2:
            assert 0<=a<=1
        #-------------------------------------------------------
        #############
        
        
        
        
        
        ############# 3. user watchlist --> arr
        # we do so we get based on 
        #
        #
        arr3 = np.zeros_like(
            genre_arr,
            dtype=np.float64
            ) 
    
        #have flattend list of genre,score
        score_for_each= c.max_rating - c.min_rating
        lis__genre_score=[]
        for movie in userdata.watchlist:    
            for genre in movie.genres:
                lis__genre_score.append((genre,score_for_each))
        
        
        #--------------kind of same in part1 and part2 ------
        #add to arr3 here with sum score for each genre
        for genre,score in lis__genre_score:
            idx= mappings__genre_idx[genre]
            arr3[idx]+= score

        # we divide each item with max element
        max_val = arr3.max()
        arr3= arr3/max_val
        
        
        # then we make sure everything within 0 to 1
        for a in arr3:
            assert 0<=a<=1
        #-------------------------------------------------------
        #############
        
        
        
        

        
        # we apply the scaling for each vector
        # we t
        recommend_genre_arr+= arr1*scaling__favorite_genres  
        recommend_genre_arr+= arr2*scaling__ratings
        recommend_genre_arr+= arr3*scaling__watchlist

        
        
        # this necisairly do not have to be within 0 to 1
        # but it should be positive

        for a in recommend_genre_arr:
            assert a>=0
            
        return recommend_genre_arr
        
    def eval_m(movie,personalized_arr):
        """
        we give it score absed ot the genre,
        allso adjust for how many genres there are.
        so dont give higher score just because it has multiple genres
        """
        total = 0.0
        count = 0
        for genre in movie.genres:
            idx = mappings__genre_idx[genre]
            total += personalized_arr[idx]
            count += 1
        
        output=total/count
        return output
        

    genre_arr = np.array(c.all_movielens_genres,dtype=object)
    
    mappings__genre_idx ={
        genre:idx 
        for idx,genre in enumerate(genre_arr)
    }
    
    
    func_args = userdata,genre_arr,scaling
    personalized_arr = get_recommendations_arr__more_advanced(*func_args)
    
    
    # score each movie
    scored_movies:np.ndarray = np.zeros(len(inp_movies))
    for i,movie in enumerate(inp_movies):
        scored_movies[i]= eval_m(movie,personalized_arr)
    
    #store movies temporarly as numpy array
    movies_arr:np.ndarray = np.array(inp_movies,dtype=object)
    
    # sort based on values in scored movies
    mask = np.argsort(scored_movies)[::-1]
    out_arr = movies_arr[mask]
    
    #convert to list of movies
    out_movies:List[Movie] = [movie for movie in out_arr]

    assert len(out_movies) == len(inp_movies)
    
    return out_movies
    
def display_test(
    movies:List[Movie],
    userdata:UserData,
    sort_func:Callable[[UserData, List[Movie], Tuple[float,float,float]], List[Movie]],
    scaling:Tuple[float,float,float],
    message=""
    )->None:
    
    sorted_movies = sort_func(movies,userdata,scaling)
    display_sorted_movies= [(i,movie.genres) for (i,movie) in enumerate(sorted_movies)] 
    
    print("\n\n\n\n--------------------------")
    print(message)
    ic(display_sorted_movies)
    






def user_A_get_watchlist()->List[Movie]:
    
    movie_ids_with_horror_genre:List[int] = [
    12, 22, 70, 92, 93, 152, 177,
    183, 188, 196, 220, 253, 273,
    285, 311, 328, 330, 332, 366,
    382, 397, 407, 426
    ]

    movies:List[Movie] 
    movies = []
    for mid in movie_ids_with_horror_genre:

        movies.append(
            Movie(
                id=mid, 
                genres=get_genres_from_mid(mid), 
                title=get_title_from_mid(mid)
            )
        )
        
    assert len(movies)==len(movie_ids_with_horror_genre)
    return movies

def user_A_get_movie_ratings()->List[Tuple[Movie,int]]:
    
    
    
    ratings: List[Tuple[Movie,int]]
    ratings = []
    
    movie_ids_with_horror_genre:List[int] = [
    8055,8062,8092,8136,8137,8138,8139,8168,8196,
    8198,8206,8220,8222,8225,8258,8265,8369,8405,
    8482,8500,8507,8519,8521,8578,8615,8626,8635,
    8670,8680,8687,8701,8703,8717,8728,8746,8747,
    8770,8790,8792,8810,8815,8825,8830,8839,8842,
    8854,8855,8861,8874,8878,
    ]

    movies:List[Movie] 
    movies = []
    for mid in movie_ids_with_horror_genre:
        
        movies.append(
            Movie(
                id=mid, 
                genres=get_genres_from_mid(mid), 
                title=get_title_from_mid(mid)
            )
        )


    # we score each movies with positive ratings
    #
    score=5
    for movie in movies:
        score+=1
        if score>9:
            score=5
        
        tup= (movie,score)
        ratings.append(tup)


    assert len(ratings)==len(movie_ids_with_horror_genre)
    return ratings




userdata_A = UserData(
    user_A_get_watchlist(),
    user_A_get_movie_ratings(),
    ['animation', 'children', 'comedy']
    )



print("\n\n\n")
print("thre should be clear difference of recommendations of:")
print("'scale favorite_genres' vs 'scale watchlist and ratings'")

display_test(
    userdata_A,
    fetch_movies(50),
    recommend_sort,
    [1,0,0],
    message=f"scale favorite_genres\n {userdata_A.favorite_genres} should be at top"
    )


display_test(
    userdata_A,
    fetch_movies(50),
    recommend_sort,
    [0,0.8,0.8],
    message="scale watchlist and ratings\n horror genre should be at top"
    )


display_test(
    userdata_A,
    fetch_movies(50),
    recommend_sort,
    [0,1,0],
    message="scale ratings"
    )
display_test(
    userdata_A,
    fetch_movies(50),
    recommend_sort,
    [0,0,1],
    message="scale watchlist"
    )





display_test(
    userdata_A,
    fetch_movies(50),
    recommend_sort,
    [0.8,0.8,0.8],
    message="equal scaling"
    )