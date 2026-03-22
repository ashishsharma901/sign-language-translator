# Sign Language Recognition API (FastAPI)

This service accepts hand sign images, compares them to an image database, and either returns a detected label or asks the user to label the new image.

Quick start

1. Create a virtual environment and install dependencies:

```bash
python -m venv .venv
source .venv/bin/activate  # or .venv\\Scripts\\activate on Windows
pip install -r requirements.txt
```

2. Run the API locally:

```bash
uvicorn app:app --reload --host 0.0.0.0 --port 8000
```

3. Use the endpoints:
- `POST /predict` - form upload: `file` (multipart). Returns detected `label` if a match is found, otherwise returns `match: false` and `image_path` to label.
- `POST /label` - JSON args `image_path` and `label` to save the uploaded image and label into the database.
- `GET /signs` - list stored signs.

Database
- Default uses SQLite (`signlang.db`). To use MySQL, set the `DATABASE_URL` environment variable before running, e.g.:

```
export DATABASE_URL="mysql+pymysql://user:pass@localhost:3306/signlang"
```

Notes on image matching
- Uses perceptual hash (phash) for quick comparisons and ORB feature matching as a fallback for robustness.
- Thresholds are conservative and can be tuned in `utils.py` and `app.py`.

Folder structure

- `app.py` — FastAPI app and endpoints
- `db.py` — SQLAlchemy engine and session
- `models.py` — SQLAlchemy models
- `utils.py` — image saving and comparison utilities
- `uploads/` — saved images (created automatically)
- `requirements.txt` — Python dependencies

Next steps / scaling suggestions
- Store feature vectors or hashes in an index (FAISS, Annoy) for O(log N) search.
- Precompute and store descriptors for fast feature matching.
- Add authentication, rate limiting, and validations for production use.
