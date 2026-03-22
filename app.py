import os
from fastapi import FastAPI, UploadFile, File, Depends, HTTPException
from fastapi.responses import JSONResponse
from sqlalchemy.orm import Session
from typing import Optional

import models
from db import engine, get_db
from models import Sign, Base
from utils import save_upload_file, compute_phash, hamming_distance_hash, orb_match_count

from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

# Create database tables
Base.metadata.create_all(bind=engine)

app = FastAPI(title='Sign Language Recognition API')

# CORS configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Mount static directories
if os.path.exists("asl_dataset"):
    app.mount("/asl_dataset", StaticFiles(directory="asl_dataset"), name="asl_dataset")
if os.path.exists("uploads"):
    app.mount("/uploads", StaticFiles(directory="uploads"), name="uploads")


def find_match(db: Session, uploaded_path: str, phash: str):
    # First pass: quick phash hamming distance
    candidates = db.query(Sign).all()
    best = None
    best_ham = None
    for c in candidates:
        if c.phash:
            ham = hamming_distance_hash(phash, c.phash)
            if best_ham is None or ham < best_ham:
                best_ham = ham
                best = c
    # phash threshold (tuneable)
    if best and best_ham is not None and best_ham <= 8:
        return best, best_ham, 'phash'

    # second pass: feature matching fallback (slower)
    best_feat = None
    best_count = 0
    for c in candidates:
        try:
            count = orb_match_count(uploaded_path, c.image_path)
        except Exception:
            count = 0
        if count > best_count:
            best_count = count
            best_feat = c
    if best_feat and best_count >= 15:
        return best_feat, best_count, 'orb'

    return None, None, None


@app.post('/predict')
async def predict(file: UploadFile = File(...), db: Session = Depends(get_db)):
    # Save upload
    path = save_upload_file(file)
    phash = compute_phash(path)
    match, score, method = find_match(db, path, phash)
    if match:
        return JSONResponse({'match': True, 'label': match.label, 'method': method, 'score': int(score)})
    else:
        # No match: prompt for label and keep file for labeling
        return JSONResponse({'match': False, 'message': 'No match found, please label this image.', 'image_path': path})


@app.post('/label')
async def label(image_path: str, label: str, db: Session = Depends(get_db)):
    if not os.path.exists(image_path):
        raise HTTPException(status_code=400, detail='image_path does not exist')
    phash = compute_phash(image_path)
    # store in DB
    s = Sign(image_path=image_path, label=label, phash=phash)
    db.add(s)
    db.commit()
    db.refresh(s)
    return {'saved': True, 'id': s.id}


@app.get('/signs')
def list_signs(db: Session = Depends(get_db)):
    signs = db.query(Sign).all()
    return [{'id': s.id, 'label': s.label, 'image_path': s.image_path} for s in signs]


@app.get('/sign/{label}')
def get_sign(label: str, db: Session = Depends(get_db)):
    sign = db.query(Sign).filter(Sign.label == label.lower()).first()
    if not sign:
        raise HTTPException(status_code=404, detail="Sign not found")
    return {'label': sign.label, 'image_path': sign.image_path}
