from flask import Flask, render_template, request
import requests
import os
from dotenv import load_dotenv
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

# Load environment variables
load_dotenv()
API_KEY = os.getenv("TMDB_API_KEY")

app = Flask(__name__)

# --------------------------------
# Create session with retry logic
# --------------------------------
session = requests.Session()

retry = Retry(
    total=3,                 # retry 3 times
    backoff_factor=1,        # wait 1s, 2s, 4s
    status_forcelist=[429, 500, 502, 503, 504]
)

adapter = HTTPAdapter(max_retries=retry)
session.mount("https://", adapter)


@app.route("/", methods=["GET", "POST"])
def index():
    recommendations = []
    error_message = None

    if request.method == "POST":
        movie_name = request.form.get("movie")

        if movie_name:
            try:
                response = session.get(
                    "https://api.themoviedb.org/3/search/movie",
                    params={
                        "api_key": API_KEY,
                        "query": movie_name
                    },
                    timeout=10
                )

                response.raise_for_status()
                data = response.json()

                if data.get("results"):
                    for movie in data["results"][:6]:
                        recommendations.append({
                            "title": movie.get("title", "No Title"),
                            "overview": movie.get("overview", "No overview available."),
                            "poster": (
                                f"https://image.tmdb.org/t/p/w500{movie.get('poster_path')}"
                                if movie.get("poster_path")
                                else "/static/no_image.png"   # ✅ Local fallback image
                            )
                        })
                else:
                    error_message = "No movies found."

            except requests.exceptions.RequestException as e:
                print("API Error:", e)
                error_message = "Unable to connect to movie server. Please try again."

    return render_template("index.html", movies=recommendations, error=error_message)


if __name__ == "__main__":
    app.run(debug=True)
