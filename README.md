---
title: Movie Recommender System
emoji: 🎬
colorFrom: blue
colorTo: indigo
sdk: gradio
sdk_version: 5.44.1
app_file: app.py
pinned: false
license: apache-2.0
---

# Movie Recommender System

Gradio app that recommends 5 similar movies given a selected title using a precomputed similarity matrix (content-based). Optionally fetches posters from TMDb if an API key is provided.

## How It Works
1. Loads movie metadata + a precomputed similarity matrix from pickles in `pickles/`.
2. When a user selects a movie, it finds the top 5 most similar titles.
3. For each recommended movie, it calls TMDb API (if `TMDB_API_KEY` set) to fetch a poster; otherwise shows a placeholder.

## Project Structure (Relevant Parts)
```
app.py                 # Gradio interface
pickles/movies_dict.pkl
pickles/similarity.pkl
models/fasttext_model.bin (not currently used at inference time)
```

## Running Locally
```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
export TMDB_API_KEY=YOUR_TMDB_KEY   # optional but recommended
python app.py
```
Open: http://127.0.0.1:7860

Expose to LAN:
```bash
HOST=0.0.0.0 python app.py
```

## Deploying to Hugging Face Spaces

1. Create a new Space (Space type: Gradio, license Apache 2.0 or your choice).
2. Push this repo contents (including `app.py`, `pickles/`, `requirements.txt`).
3. Add a Repo Secret for the TMDb API key (Settings → Secrets):
	- Name: `TMDB_API_KEY`
	- Value: your key
4. Space will auto-build using `requirements.txt` and run `app.py` (as declared in the frontmatter above).

### Initial Push Example
```bash
huggingface-cli login            # if not already logged in
huggingface-cli repo create your-username/movie-recommender --type=space --sdk=gradio
git init
git remote add origin https://huggingface.co/spaces/your-username/movie-recommender
git add .
git commit -m "Initial commit: movie recommender gradio space"
git push -u origin main
```

### Secrets
In the Space UI: Settings → Repository secrets → Add `TMDB_API_KEY`.

### Updating
Just commit & push to `main` (or a PR branch and merge) and the Space rebuilds automatically.

## Optimizing Build (Optional)
If you want faster Space builds, you can remove unused packages from `requirements.txt` (e.g., `streamlit`, `flask`, `ipykernel`, `fasttext` if not used at inference). Keep only:
```
gradio
numpy
pandas
scikit-learn
requests
python-dotenv
```
Retain others only if actually needed.

## Environment Variables
`TMDB_API_KEY` (optional): Without it, posters fall back to placeholder images.

## License
Apache-2.0 (adjust in frontmatter if you change this).

## Future Ideas
- Add hybrid (content + collaborative) signals.
- Cache TMDb lookups to reduce API calls.
- Add search-as-you-type (Gradio `Textbox` + filtering) for large title lists.
- Show additional metadata (release year, genres, overview snippets).

---
Feel free to open issues or PRs to improve the recommender or UI.
