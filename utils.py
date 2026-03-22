import os
import uuid
import numpy as np
from PIL import Image
import cv2

UPLOAD_DIR = os.path.join(os.path.dirname(__file__), 'uploads')
os.makedirs(UPLOAD_DIR, exist_ok=True)

def save_upload_file(upload_file, prefix='img'):
    ext = os.path.splitext(upload_file.filename)[1] or '.jpg'
    filename = f"{prefix}_{uuid.uuid4().hex}{ext}"
    file_path = os.path.join(UPLOAD_DIR, filename)
    with open(file_path, 'wb') as f:
        f.write(upload_file.file.read())
    return file_path

def compute_phash(image_path, hash_size=8):
    # Perceptual hash using DCT (phash)
    img = Image.open(image_path).convert('L').resize((hash_size * 4, hash_size * 4), Image.ANTIALIAS)
    pixels = np.asarray(img, dtype=np.float32)
    # DCT
    dct = cv2.dct(pixels)
    dctlow = dct[:hash_size, :hash_size]
    med = np.median(dctlow)
    diff = dctlow > med
    # Convert to hex string
    phash = ''.join(['1' if v else '0' for v in diff.flatten()])
    # return as hex representation for compact storage
    return '{:0{}x}'.format(int(phash, 2), len(phash) // 4)

def hamming_distance_hash(h1, h2):
    # both hex strings
    x1 = int(h1, 16)
    x2 = int(h2, 16)
    xor = x1 ^ x2
    return xor.bit_count()

def orb_match_count(path1, path2, min_match=10):
    img1 = cv2.imread(path1, cv2.IMREAD_GRAYSCALE)
    img2 = cv2.imread(path2, cv2.IMREAD_GRAYSCALE)
    if img1 is None or img2 is None:
        return 0
    orb = cv2.ORB_create()
    kp1, des1 = orb.detectAndCompute(img1, None)
    kp2, des2 = orb.detectAndCompute(img2, None)
    if des1 is None or des2 is None:
        return 0
    bf = cv2.BFMatcher(cv2.NORM_HAMMING, crossCheck=True)
    matches = bf.match(des1, des2)
    matches = sorted(matches, key=lambda x: x.distance)
    # count of good matches with small distance
    good = [m for m in matches if m.distance < 60]
    return len(good)
