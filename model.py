import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

# Load dataset
movies = pd.read_csv("movies.csv")

# Fill null values
movies["overview"] = movies["overview"].fillna("")
movies["genres"] = movies["genres"].fillna("")
movies["keywords"] = movies["keywords"].fillna("")

# Combine features
movies["tags"] = movies["overview"] + " " + movies["genres"] + " " + movies["keywords"]

# Convert text to vectors
tfidf = TfidfVectorizer(stop_words="english")
vectors = tfidf.fit_transform(movies["tags"])

# Compute similarity matrix
similarity = cosine_similarity(vectors)

def recommend(movie_name):
    movie_name = movie_name.lower()
    
    if movie_name not in movies["title"].str.lower().values:
        return ["Movie not found in dataset."]
    
    index = movies[movies["title"].str.lower() == movie_name].index[0]
    
    distances = list(enumerate(similarity[index]))
    distances = sorted(distances, key=lambda x: x[1], reverse=True)[1:6]
    
    recommendations = []
    for i in distances:
        recommendations.append(movies.iloc[i[0]].title)
    
    return recommendations
