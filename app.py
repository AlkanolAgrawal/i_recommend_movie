import os
import pickle
import requests
import pandas as pd
import gradio as gr
from dotenv import load_dotenv

load_dotenv()


movies_dict = pickle.load(open('pickles/movies_dict.pkl','rb'))
movies_df = pd.DataFrame(movies_dict)
movie_list = movies_df['title'].values

similarity = pickle.load(open('pickles/similarity.pkl','rb'))

def fetch_poster(movie_id):
    """Fetch poster URL from TMDB or return a placeholder image on error."""
    API_KEY = os.getenv("TMDB_API_KEY")
    if not API_KEY:
        return "https://via.placeholder.com/500x750?text=No+API+Key"

    url = f"https://api.themoviedb.org/3/movie/{movie_id}?api_key={API_KEY}&language=en-US"
    try:
        response = requests.get(url, timeout=5)
        response.raise_for_status()
        data = response.json()
    except requests.exceptions.Timeout:
        return "https://via.placeholder.com/500x750?text=Timeout"
    except requests.exceptions.RequestException as e:
        print(f"API request failed: {e}")
        return "https://via.placeholder.com/500x750?text=Error"

    poster_path = data.get('poster_path')
    if poster_path:
        return f"https://image.tmdb.org/t/p/w500/{poster_path}"
    return "https://via.placeholder.com/500x750?text=No+Image"


def recommend(movie):
    """Return top 5 recommended movie titles and their poster URLs for a given movie title."""
    if movie not in movies_df['title'].values:
        return [], []
    movie_index = movies_df[movies_df['title'] == movie].index[0]
    distances = similarity[movie_index]
    movies_list1 = sorted(list(enumerate(distances)), reverse=True, key=lambda x: x[1])[1:6]

    recommended_movies = []
    recommended_movies_posters = []
    for i in movies_list1:
        movie_id = movies_df.iloc[i[0]].movie_id
        title = movies_df.iloc[i[0]].title
        recommended_movies.append(title)
        recommended_movies_posters.append(fetch_poster(movie_id))
    return recommended_movies, recommended_movies_posters
def _gr_recommend(movie):
    """Wrapper for Gradio callback returning gallery items and a status message."""
    if not movie:
        return [], "Please select a movie."
    movies, posters = recommend(movie)
    if not movies:
        return [], f"No recommendations found for '{movie}'."
    # Gradio Gallery accepts list of (image, caption)
    gallery_items = [(posters[i], movies[i]) for i in range(len(movies))]
    return gallery_items, f"Top 5 recommendations for **{movie}**"


with gr.Blocks(title="Movie Recommender System") as demo:
    gr.Markdown("# Movie Recommender System\nSelect a movie to get 5 similar recommendations.")
    movie_input = gr.Dropdown(choices=sorted(movie_list), label="Movie", value=None)
    recommend_btn = gr.Button("Show Recommendation")
    gallery = gr.Gallery(label="Recommended Movies", columns=5, height="auto")
    status_md = gr.Markdown(visible=True)

    recommend_btn.click(fn=_gr_recommend, inputs=movie_input, outputs=[gallery, status_md])

if __name__ == "__main__":
    # Environment-configurable launch params
    host = os.getenv("HOST", "127.0.0.1")  # use 0.0.0.0 to expose on LAN
    port = int(os.getenv("PORT", "7860"))
    share = os.getenv("GRADIO_SHARE", "false").lower() in {"1", "true", "yes"}
    demo.launch(server_name=host, server_port=port, share=share)
