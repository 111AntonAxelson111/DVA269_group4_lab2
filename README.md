


# Dataset 

plotsummaries:
https://www.kaggle.com/datasets/shubhamchandra235/imdb-and-tmdb-movie-metadata-big-dataset-1m/data
 
movielens dataset:
https://www.kaggle.com/datasets/grouplens/movielens-20m-dataset

The movielens dataset has info of movies and rating data for batch evaluations.



# File tree when setup.py has been executed and server.py is ready to be used
```

Size         Hierarchy
──────────   ─────────
7,39   KB    ├───embeddings.py
15,37  MB    ├───main.db
15,25  KB    ├───movie_populate.py
31      B    ├───README.md
8,02   KB    ├───setup.py
6,25   KB    ├───shared.py
             │
1,79   GB    ├───data
949,91 MB    │   ├───IMDB_TMDB_PLOT_SUMMARIES
28,6   KB    │   │   ├───!notes.txt
949,88 MB    │   │   └───IMDB TMDB Movie Metadata Big Dataset (1M).csv
885,45 MB    │   └───MOVIELENS
2,55   KB    │       ├───!notes.txt
204,39 MB    │       ├───genome_scores.csv
19,89  KB    │       ├───genome_tags.csv
526,69 KB    │       ├───link.csv
1,42   MB    │       ├───movie.csv
658,37 MB    │       ├───rating.csv
20,72  MB    │       └───tag.csv
             │
40,24  MB    ├───embeddings
117     B    │   ├───embeddings_extra_metadata.json
943,68 KB    │   ├───embeddings_movieids.npy
39,32  MB    │   └───embeddings.npy
             │
3,45   KB    └───testing_and_analyse
3,45   KB        └───view_rows__IMDB_TMDB_MOVIES_CSV.py

Files    Folders    Total Items    Depth    Total Size    Execution Time
─────    ───────    ───────────    ─────    ──────────    ──────────────
19       5          24             2        1,85   GB     939 ms
```




# How make it work on your system 

1. Download all the files

2. Download movielens dataset and put the files in data\MOVELENS folder. This is link to where it can be downloaded: https://www.kaggle.com/datasets/grouplens/movielens-20m-dataset

3. Download dataset including movie overview texts and place .csv file in folder data\IMDB_TMDB_PLOT_SUMMARIES. This is link to where it can be downloaded: https://www.kaggle.com/datasets/shubhamchandra235/imdb-and-tmdb-movie-metadata-big-dataset-1m/data

4. Run setup.py.

5. After setup.py has been run successfully then run server.py. Now system should be working.


